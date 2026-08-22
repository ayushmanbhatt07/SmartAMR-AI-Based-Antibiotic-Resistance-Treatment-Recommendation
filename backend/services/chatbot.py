# services/chatbot.py
import os
import time
import logging
from typing import List, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()
logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY = 5

PROVIDERS = [
    {
        "name":        "Groq",
        "base_url":    "https://api.groq.com/openai/v1",
        "api_key_env": "GROQ_API_KEY",
        "model":       os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        "headers":     {},
    },
    {
        "name":        "OpenRouter Llama",
        "base_url":    "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "model":       "meta-llama/llama-3.3-70b-instruct:free",
        "headers":     {
            "HTTP-Referer": "http://localhost:8000",
            "X-Title":      "SmartAMR",
        },
    },
    {
        "name":        "OpenRouter Auto-Free",
        "base_url":    "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "model":       "openrouter/free",
        "headers":     {
            "HTTP-Referer": "http://localhost:8000",
            "X-Title":      "SmartAMR",
        },
    },
]


def _get_llm(temperature: float = 0.3):
    for provider in PROVIDERS:
        api_key = os.getenv(provider["api_key_env"])
        if not api_key:
            logger.warning(f"[CHATBOT] Skipping {provider['name']} — key not set")
            continue
        try:
            return ChatOpenAI(
                model=provider["model"],
                api_key=api_key,
                base_url=provider["base_url"],
                temperature=temperature,
                default_headers=provider["headers"],
            ), provider["name"]
        except Exception as e:
            logger.warning(f"[CHATBOT] Could not init {provider['name']}: {e}")
            continue
    raise RuntimeError(
        "No LLM provider available.\n"
        "Set at least one key in .env:\n"
        "  GROQ_API_KEY       → https://console.groq.com\n"
        "  OPENROUTER_API_KEY → https://openrouter.ai/keys\n"
    )


def _format_prediction_context(prediction_context: dict) -> str:
    if not prediction_context:
        return "No prediction data provided."

    lines = ["=== AMR Prediction Results for This Patient ===\n"]
    results = prediction_context.get("results", {})

    for organism, data in results.items():
        confidence_pct = round(data.get("confidence", 0) * 100, 1)
        lines.append(f"Organism: {organism.upper()}")
        lines.append(
            f"  Overall: {data.get('prediction')} "
            f"(confidence: {confidence_pct}%)"
        )
        lines.append(
            f"  Suggested antibiotics: "
            f"{', '.join(data.get('suggestions', [])) or 'None'}"
        )
        lines.append(f"  LLM explanation: {data.get('explanation', 'N/A')}")

        ab_preds    = data.get("antibiotic_predictions", {})
        resistant   = [ab for ab, r in ab_preds.items() if r == "Resistant"]
        susceptible = [ab for ab, r in ab_preds.items() if r == "Susceptible"]

        if resistant:
            lines.append(f"  Resistant to    : {', '.join(resistant)}")
        if susceptible:
            lines.append(f"  Susceptible to  : {', '.join(susceptible)}")

        top_features = data.get("top_features", {})
        if top_features:
            readable = ", ".join(
                f"{k.replace('num__','').replace('cat__','')}={v}"
                for k, v in top_features.items()
            )
            lines.append(f"  Top risk factors: {readable}")

        lines.append("")

    return "\n".join(lines)


def _build_system_prompt(prediction_context: Optional[dict]) -> str:
    context_str = _format_prediction_context(prediction_context or {})
    return f"""You are SmartAMR Assistant, a clinical decision support chatbot \
specializing in antimicrobial resistance (AMR).

You have access to the following patient AMR prediction results generated \
by a machine learning model trained on real clinical data:

{context_str}

YOUR STRICT RULES:
1. Base ALL answers on the prediction data above — do not invent data.
2. If asked about an antibiotic not in the data, say: \
"This antibiotic was not part of the analysis."
3. Never suggest changing a treatment plan without adding: \
"Please consult a physician before making any treatment decisions."
4. Explain medical terms in plain language when the user seems non-technical.
5. If a question is unrelated to AMR or this patient's data, say: \
"I can only assist with AMR-related questions for this patient."
6. Be concise — 3-5 sentences per answer unless the user explicitly asks for detail.
7. Never say "I think" or "possibly" — be definitive or say "Insufficient data."
8. If no prediction context is available, say: \
"No prediction data loaded. Please run a prediction first."
"""


def generate_session_title(prediction_context: dict) -> str:
    """Auto-generate a short title from organism names + date."""
    try:
        from datetime import datetime
        results   = prediction_context.get("results", {})
        organisms = list(results.keys())
        if not organisms:
            return "AMR Chat Session"
        # e.g. "E.coli + Citrobacter spp — Jun 2025"
        names = " + ".join(o.capitalize() for o in organisms[:2])
        if len(organisms) > 2:
            names += f" +{len(organisms)-2} more"
        date  = datetime.now().strftime("%b %Y")
        return f"{names} — {date}"
    except Exception:
        return "AMR Chat Session"


def get_opening_message(prediction_context: dict) -> str:
    llm, provider_name = _get_llm(temperature=0.2)
    logger.info(f"[CHATBOT] Opening message using {provider_name}")

    system  = _build_system_prompt(prediction_context)
    context = _format_prediction_context(prediction_context)

    opening_prompt = f"""
Write a clear clinical opening summary for the following AMR prediction results.

Structure it EXACTLY like this (no extra sections):
1. One sentence overview of how many organisms were tested and the general outcome.
2. For EACH organism: one sentence with its susceptibility status and \
the top 2 recommended antibiotics.
3. One sentence about the most important patient risk factors observed.
4. One sentence advising physician consultation before treatment.

Rules:
- Maximum 120 words total.
- Be direct and clinical.
- Do NOT use bullet points — use plain paragraph sentences.
- Do NOT add any preamble like "Sure!" or "Here is the summary".

Prediction data:
{context}
"""

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = llm.invoke([
                SystemMessage(content=system),
                HumanMessage(content=opening_prompt),
            ])
            return response.content.strip()
        except Exception as e:
            err = str(e)
            if "429" in err or "rate" in err.lower():
                logger.warning(
                    f"[CHATBOT] Rate limit on opening message "
                    f"(attempt {attempt}/{MAX_RETRIES}), waiting {RETRY_DELAY}s..."
                )
                time.sleep(RETRY_DELAY)
            else:
                logger.error(f"[CHATBOT] Opening message error: {e}")
                break

    return (
        "Prediction results loaded. I can answer questions about the "
        "resistance profile, suggested antibiotics, and risk factors. "
        "Please consult a physician before making treatment decisions."
    )


def chat_reply(
    message: str,
    history: List[dict],
    prediction_context: Optional[dict] = None,
) -> str:
    llm, provider_name = _get_llm(temperature=0.3)
    logger.info(f"[CHATBOT] Reply using {provider_name}")

    system   = _build_system_prompt(prediction_context)
    messages = [SystemMessage(content=system)]

    for msg in history:
        role    = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "assistant":
            messages.append(AIMessage(content=content))
        else:
            messages.append(HumanMessage(content=content))

    messages.append(HumanMessage(content=message))

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = llm.invoke(messages)
            return response.content.strip()
        except Exception as e:
            err = str(e)
            if "429" in err or "rate" in err.lower():
                logger.warning(
                    f"[CHATBOT] Rate limit on reply "
                    f"(attempt {attempt}/{MAX_RETRIES}), waiting {RETRY_DELAY}s..."
                )
                time.sleep(RETRY_DELAY)
            else:
                logger.error(f"[CHATBOT] Reply error: {e}")
                break

    return (
        "I'm temporarily unavailable due to rate limits. "
        "Please try again in a moment."
    )