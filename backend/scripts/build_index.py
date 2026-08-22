# scripts/build_index.py
from pathlib import Path
import sys

import pandas as pd
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# ── Path setup ────────────────────────────────────────────────────────────────
BACKEND_DIR  = Path(__file__).resolve().parents[1]
DATA_DIR     = BACKEND_DIR / "data"
RAW_DOCS_DIR = DATA_DIR / "raw_docs"
INDEX_DIR    = DATA_DIR / "faiss_amr_index"

sys.path.insert(0, str(BACKEND_DIR))
load_dotenv(BACKEND_DIR / ".env")

# ── Antibiotic columns from your CSV (exact names) ────────────────────────────
ANTIBIOTIC_COLS = [
    "AMX/AMP", "AMC", "CZ", "FOX", "CTX/CRO", "IPM", "GEN", "AN",
    "Acide nalidixique", "ofx", "CIP", "C", "Co-trimoxazole", "Furanes", "colistine",
]

# ── One-hot species columns → plain species names ─────────────────────────────
SPECIES_COLS = {
    "Souches_acinetobacter baumannii": "Acinetobacter baumannii",
    "Souches_citrobacter spp":         "Citrobacter spp",
    "Souches_enterobacteria spp":      "Enterobacteria spp",
    "Souches_escherichia coli":        "Escherichia coli",
    "Souches_klebsiella pneumoniae":   "Klebsiella pneumoniae",
    "Souches_morganella morganii":     "Morganella morganii",
    "Souches_proteus mirabilis":       "Proteus mirabilis",
    "Souches_pseudomonas aeruginosa":  "Pseudomonas aeruginosa",
    "Souches_serratia marcescens":     "Serratia marcescens",
}

print("Loading embedding model (this may download on first run)...")
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
print("Embedding model loaded.")

docs = []

print("\nProcessing source documents:")

# ── 1. PDFs (EUCAST, WHO — optional, skip if folder empty) ───────────────────
if RAW_DOCS_DIR.exists():
    pdf_files = list(RAW_DOCS_DIR.glob("**/*.pdf"))
    if pdf_files:
        print(f"  - Loading {len(pdf_files)} PDFs from {RAW_DOCS_DIR}...")
        loader = DirectoryLoader(
            str(RAW_DOCS_DIR), glob="**/*.pdf", loader_cls=PyPDFLoader
        )
        raw    = loader.load()
        chunks = RecursiveCharacterTextSplitter(
            chunk_size=800, chunk_overlap=100
        ).split_documents(raw)
        for chunk in chunks:
            chunk.metadata["category"] = "guideline"
        docs.extend(chunks)
        print(f"  -> PDFs: {len(chunks)} chunks.")
    else:
        print("  - No PDFs found in raw_docs/ — skipping.")

# ── 2. CARD resistance database (optional) ───────────────────────────────────
card_path = RAW_DOCS_DIR / "aro_index.tsv"
if card_path.exists():
    print(f"  - Loading CARD data from {card_path}...")
    card_df = pd.read_csv(card_path, sep="\t", on_bad_lines="skip")
    for _, row in card_df.iterrows():
        mechanism  = row.get("Resistance Mechanism", "unknown")
        drug_class = row.get("Drug Class", "unknown")
        gene_fam   = row.get("AMR Gene Family", "unknown")
        text = (
            f"Resistance mechanism: {mechanism}. "
            f"Drug class affected: {drug_class}. "
            f"AMR gene family: {gene_fam}."
        )
        docs.append(Document(
            page_content=text,
            metadata={"source": "CARD", "category": "mechanism"},
        ))
    print(f"  -> CARD: {len(card_df)} documents.")
else:
    print("  - No aro_index.tsv found — skipping CARD data.")

# ── 3. Your dataset — reconstruct species from one-hot columns ───────────────
dataset_path = DATA_DIR / "amr_dataset.csv"
if dataset_path.exists():
    print(f"  - Loading dataset from {dataset_path}...")
    df = pd.read_csv(dataset_path)

    # Reconstruct plain species name from one-hot columns
    def get_species_name(row):
        for col, name in SPECIES_COLS.items():
            if col in row.index and row[col] == 1.0:
                return name
        return None

    df["_species"] = df.apply(get_species_name, axis=1)

    # Drop rows where no species was identified
    df_valid = df[df["_species"].notna()].copy()
    print(f"  - {len(df_valid)} rows with identified species out of {len(df)} total.")

    count = 0
    for species_name, grp in df_valid.groupby("_species"):
        for ab in ANTIBIOTIC_COLS:
            if ab not in grp.columns:
                continue
            sus   = int((grp[ab] == 0).sum())
            res   = int((grp[ab] == 1).sum())
            total = sus + res
            if total == 0:
                continue
            pct  = round(sus / total * 100, 1)
            text = (
                f"Local clinical data — {species_name} vs {ab}: "
                f"{sus}/{total} cases susceptible ({pct}%), "
                f"{res}/{total} resistant ({100 - pct}%)."
            )
            docs.append(Document(
                page_content=text,
                metadata={
                    "source":    "local_dataset",
                    "category":  "statistics",
                    "organism":  species_name,
                    "antibiotic": ab,
                },
            ))
            count += 1

    print(f"  -> Dataset: {count} stat documents for "
          f"{df_valid['_species'].nunique()} species.")
else:
    print(f"  - amr_dataset.csv not found at {dataset_path}")

# ── 4. Build and save index ───────────────────────────────────────────────────
print(f"\nTotal documents to embed: {len(docs)}")

if not docs:
    print("Adding dummy document for testing.")
    docs.append(Document(page_content="Dummy guideline for testing.", metadata={"category": "guideline"}))


print("\nBuilding FAISS index (may take a few minutes)...")
INDEX_DIR.mkdir(parents=True, exist_ok=True)
db = FAISS.from_documents(docs, embeddings)
db.save_local(str(INDEX_DIR))
print(f"✅ FAISS index saved to {INDEX_DIR}/")