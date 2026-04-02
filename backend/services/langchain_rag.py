# services/langchain_rag.py

import os
import time
import logging
from dotenv import load_dotenv
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import BaseModel, Field
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.retrievers import EnsembleRetriever  # Standard modern import
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

load_dotenv()
logger = logging.getLogger(__name__)

BASE_DIR  = Path(__file__).resolve().parents[1]
INDEX_DIR = BASE_DIR / "data" / "faiss_amr_index"

MAX_RETRIES = 3   # retries per provider on 429
RETRY_DELAY = 5   # seconds between retries

# ── Provider priority list ────────────────────────────────────────────────────
# Add keys to backend/.env:
#   GROQ_API_KEY=...        → https://console.groq.com           (14,400 req/day)
#   GOOGLE_API_KEY=...      → https://aistudio.google.com/apikey (most generous)
#   OPENROUTER_API_KEY=...  → https://openrouter.ai/settings/keys (200 req/day)

PROVIDERS = [
    {
        # Fastest — 14,400 req/day free
        "name":        "Groq",
        "base_url":    "https://api.groq.com/openai/v1",
        "api_key_env": "GROQ_API_KEY",
        "model":       "llama-3.3-70b-versatile",
        "headers":     {},
        "model_kwargs": {},
    },
    {
        # Most generous free tier
        "name":        "Google AI Studio",
        "base_url":    "https://generativelanguage.googleapis.com/v1beta/openai/",
        "api_key_env": "GOOGLE_API_KEY",
        "model":       "gemini-2.0-flash",
        "headers":     {},
        "model_kwargs": {},
    },
    {
        # ✅ Confirmed working in this project
        "name":        "OpenRouter Gemma",
        "base_url":    "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "model":       "google/gemma-3-27b-it:free",
        "headers":     {
            "HTTP-Referer": "http://localhost:8000",
            "X-Title":      "SmartAMR",
        },
        "model_kwargs": {},
    },
    {
        # ✅ Auto-picks any available free model — never fails due to 429
        "name":        "OpenRouter Auto-Free",
        "base_url":    "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "model":       "openrouter/free",
        "headers":     {
            "HTTP-Referer": "http://localhost:8000",
            "X-Title":      "SmartAMR",
        },
        "model_kwargs": {},
    },
]

# ── Output Schema ─────────────────────────────────────────────────────────────
class AMROutput(BaseModel):
    explanation: str = Field(
        description="2-3 sentence explanation of the resistance pattern"
    )
    suggestions: List[str] = Field(
        description="2-4 antibiotic names likely to be effective"
    )


# ── Build retrievers + parser once and cache ──────────────────────────────────
@lru_cache(maxsize=1)
def _build_retrievers_and_parser():
    if not INDEX_DIR.exists():
        raise FileNotFoundError(
            f"FAISS index not found at '{INDEX_DIR}'. "
            f"Run `python scripts/build_vector_db.py` first."
        )

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    faiss_db = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    faiss_retriever = faiss_db.as_retriever(search_kwargs={"k": 4})

    all_docs = list(faiss_db.docstore._dict.values())
    bm25_retriever = BM25Retriever.from_documents(all_docs)
    bm25_retriever.k = 4

    ensemble = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever],
        weights=[0.4, 0.6],
    )

    parser = PydanticOutputParser(pydantic_object=AMROutput)

    return ensemble, parser


# ── _build_chain() — no-arg, kept for backward compat with main.py ───────────
@lru_cache(maxsize=1)
def _build_chain():
    try:
        _build_retrievers_and_parser()
        logger.info("[RAG] Retrievers and parser pre-loaded successfully.")
    except FileNotFoundError as e:
        raise e
    return None


# ── Internal: build LCEL chain for a specific LLM ────────────────────────────
def _make_chain(llm, ensemble, parser):

    # PromptTemplate (single human turn) — works for ALL providers incl. Gemma
    prompt = PromptTemplate.from_template("""
You are a clinical microbiologist assistant helping recommend antibiotics.
Your ONLY job is to analyze the retrieved guidelines and return a valid JSON response.

════════════════════════════════════════════
STRICT RULES — NEVER VIOLATE THESE:
════════════════════════════════════════════
1. ONLY recommend antibiotics that are explicitly mentioned in the retrieved guidelines below.
2. If the retrieved guidelines do NOT mention a specific antibiotic for this organism, do NOT suggest it.
3. Do NOT use your training knowledge to suggest antibiotics — ONLY use the context below.
4. If context is insufficient, set suggestions to ["Insufficient data — consult a specialist"].
5. Do NOT invent resistance mechanisms, gene names, or clinical facts.
6. Do NOT repeat the patient data back in the explanation.
7. Explanation must be exactly 2-3 sentences — no more, no less.
8. Never say "I think", "possibly", "may", "might", or "could" — be definitive or say "Insufficient data".

════════════════════════════════════════════
RETRIEVED CLINICAL GUIDELINES (use ONLY this):
════════════════════════════════════════════
{context}

════════════════════════════════════════════
LOCAL DATABASE STATISTICS:
════════════════════════════════════════════
{local_stats}

════════════════════════════════════════════
PATIENT CASE:
════════════════════════════════════════════
Bacterial species  : {species}
Resistance profile : {prediction}
Top SHAP features  : {top_features}

════════════════════════════════════════════
RESPONSE INSTRUCTIONS:
════════════════════════════════════════════
{format_instructions}

IMPORTANT: Return ONLY the JSON object. No explanation text before or after the JSON.
Do NOT wrap in markdown code blocks. Do NOT add any preamble.
Example of a valid response:
{{"explanation": "This organism shows resistance to beta-lactams based on retrieved guidelines. Local data confirms 78% resistance rate. Aminoglycosides remain effective according to EUCAST breakpoints.", "suggestions": ["Gentamicin", "Amikacin"]}}
""")

    def retrieve_context(x: dict) -> str:
        query = (
            f"Organism: {x['species']} | "
            f"Resistance prediction: {x['prediction']} | "
            f"Features: {x['top_features']}"
        )
        docs = ensemble.invoke(query)
        return "\n\n".join(d.page_content for d in docs)

    chain = (
        {
            "context":             RunnableLambda(retrieve_context),
            "local_stats":         RunnableLambda(lambda x: x["local_stats"]),
            "species":             RunnableLambda(lambda x: x["species"]),
            "prediction":          RunnableLambda(lambda x: x["prediction"]),
            "top_features":        RunnableLambda(lambda x: str(x["top_features"])),
            "format_instructions": RunnableLambda(lambda _: parser.get_format_instructions()),
        }
        | prompt
        | llm
        | parser
    )

    return chain


# ── Public API ────────────────────────────────────────────────────────────────
def generate_suggestions(
    species: str,
    prediction: str,
    top_features: dict,
    local_stats: str = "",
) -> AMROutput:

    ensemble, parser = _build_retrievers_and_parser()

    payload = {
        "species":      species,
        "prediction":   prediction,
        "top_features": top_features,
        "local_stats":  local_stats or "No local statistics available.",
    }

    # ── Try each provider; retry on 429, skip on any other error ─────────
    for provider in PROVIDERS:
        api_key = os.getenv(provider["api_key_env"])
        if not api_key:
            logger.warning(
                f"[RAG] Skipping {provider['name']} — "
                f"{provider['api_key_env']} not set in .env"
            )
            continue

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(
                    f"[RAG] Trying {provider['name']} | "
                    f"model={provider['model']} | attempt={attempt}"
                )

                # ── FIXED: Updated to modern LangChain parameters ──
                llm = ChatOpenAI(
                    model=provider["model"],
                    api_key=api_key,               # Changed from openai_api_key
                    base_url=provider["base_url"], # Changed from openai_api_base
                    temperature=0,
                    default_headers=provider["headers"],
                    model_kwargs=provider.get("model_kwargs", {}),
                )

                result = _make_chain(llm, ensemble, parser).invoke(payload)
                logger.info(f"[RAG] ✅ Success with {provider['name']}")
                return result

            except Exception as e:
                err = str(e)
                if "429" in err or "rate" in err.lower():
                    logger.warning(
                        f"[RAG] ⚠️ Rate limited on {provider['name']} "
                        f"(attempt {attempt}/{MAX_RETRIES}). "
                        f"Waiting {RETRY_DELAY}s..."
                    )
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error(f"[RAG] ❌ Error on {provider['name']}: {e}")
                    break  # skip to next provider

        logger.warning(
            f"[RAG] Exhausted retries for {provider['name']}, "
            f"trying next provider..."
        )

    raise RuntimeError(
        "[RAG] All providers failed or are rate-limited.\n"
        "→ Make sure at least one key is set in your .env:\n"
        "   GROQ_API_KEY       → https://console.groq.com\n"
        "   GOOGLE_API_KEY     → https://aistudio.google.com/apikey\n"
        "   OPENROUTER_API_KEY → https://openrouter.ai/settings/keys\n"
    )