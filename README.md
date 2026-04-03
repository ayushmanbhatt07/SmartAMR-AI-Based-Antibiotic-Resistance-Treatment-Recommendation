# 🧬 SmartAMR — AI-Based Antibiotic Resistance & Treatment Recommendation

> A clinical decision-support backend that predicts antibiotic resistance patterns using machine learning, explains predictions with SHAP, retrieves treatment guidelines via RAG (Retrieval-Augmented Generation), and provides an interactive AMR chatbot — all powered by a FastAPI REST API.

---

## 📌 Overview

Antimicrobial Resistance (AMR) is a growing global health crisis where bacteria become resistant to antibiotics, making infections increasingly difficult to treat. **SmartAMR** addresses this by combining machine learning, explainable AI, and large language models into a unified clinical recommendation system.

Given a patient's profile and a bacterial species, the system:
1. **Predicts** resistance/susceptibility across **15 antibiotics** simultaneously using a multi-label ML model.
2. **Explains** predictions by identifying the top contributing patient risk factors using **SHAP**.
3. **Retrieves** relevant clinical guidelines (EUCAST, WHO) and local database statistics, then uses an **LLM** to generate actionable antibiotic suggestions.
4. **Enables** a stateful, context-aware **AMR chatbot** for follow-up clinical questions — with full session history persisted in a SQL database.

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                        │
│                                                            │
│  ┌──────────┐  ┌────────────────┐  ┌───────────────────┐  │
│  │  /auth   │  │   /predict     │  │      /chat        │  │
│  │ Signup   │  │ Single + Batch │  │ Start / Message   │  │
│  │ Login    │  │ Prediction     │  │ Sessions / History│  │
│  └──────────┘  └────────┬───────┘  └────────┬──────────┘  │
│                         │                   │              │
│               ┌─────────▼─────────┐  ┌──────▼───────────┐ │
│               │  ML Pipeline      │  │  Chatbot Service │ │
│               │  (XGBoost/sklearn)│  │  (LangChain LLM) │ │
│               │  + SHAP           │  └──────────────────┘ │
│               └─────────┬─────────┘                        │
│                         │                                  │
│               ┌─────────▼─────────────────────────────┐   │
│               │          RAG Service                  │   │
│               │  FAISS (dense) + BM25 (sparse)        │   │
│               │  EnsembleRetriever → LLM (multi-prov) │   │
│               └───────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────▼──────────────┐
              │         MySQL Database        │
              │  users / predictions /        │
              │  chat_sessions / chat_messages│
              └──────────────────────────────┘
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| **API Framework** | FastAPI + Uvicorn |
| **ML Model** | Scikit-learn Pipeline (XGBoost multi-label classifier) |
| **Explainability** | SHAP (TreeExplainer) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (HuggingFace) |
| **Vector Store** | FAISS (dense retrieval) |
| **Sparse Retrieval** | BM25Retriever |
| **Hybrid Retrieval** | LangChain EnsembleRetriever (BM25 40% + FAISS 60%) |
| **LLM Orchestration** | LangChain LCEL |
| **LLM Providers** | Groq (Llama 3.3 70B), Google AI Studio (Gemini 2.0 Flash), OpenRouter |
| **Database** | MySQL + SQLAlchemy ORM (PyMySQL driver) |
| **Auth** | JWT (python-jose) + bcrypt password hashing |
| **Data** | Pandas, NumPy |
| **Config** | pydantic-settings + python-dotenv |

---

## 📂 Project Structure

```
SmartAMR/
└── backend/
    ├── main.py                   # FastAPI app entry point
    ├── requirements.txt          # Python dependencies
    ├── .env                      # Environment configuration (see below)
    │
    ├── core/
    │   ├── config.py             # Settings (DB, JWT, API keys via pydantic-settings)
    │   ├── model_loader.py       # Lazy-loads ML model (auto-downloads from Google Drive)
    │   ├── explainability.py     # SHAP-based top feature extraction
    │   └── security.py           # JWT creation/validation, password hashing
    │
    ├── routes/
    │   ├── auth.py               # POST /auth/signup, POST /auth/login
    │   ├── predict.py            # POST /predict/, POST /predict/batch
    │   └── chat.py               # POST /chat/start, /chat/message, GET /chat/sessions, etc.
    │
    ├── services/
    │   ├── langchain_rag.py      # RAG pipeline: retrievers + multi-provider LLM fallback
    │   ├── chatbot.py            # AMR chatbot with session memory + multi-provider LLM
    │   └── sql_stats.py          # Queries historical prediction stats from MySQL
    │
    ├── models/
    │   ├── user.py               # SQLAlchemy User model
    │   ├── prediction.py         # SQLAlchemy Prediction model
    │   └── chat_history.py       # SQLAlchemy ChatSession + ChatMessage models
    │
    ├── schemas/
    │   ├── user.py               # Pydantic UserCreate schema
    │   ├── prediction.py         # PredictionRequest / PredictionResponse schemas
    │   └── chat.py               # ChatRequest / ChatResponse / session schemas
    │
    ├── db/
    │   ├── database.py           # SQLAlchemy engine + session factory
    │   └── init_db.py            # Creates all tables on startup
    │
    ├── scripts/
    │   └── build_index.py        # One-time script: builds FAISS vector index
    │
    └── data/
        ├── amr_dataset.csv       # Primary clinical AMR dataset (~1MB)
        ├── faiss_amr_index/      # Pre-built FAISS index (generated by build_index.py)
        └── raw_docs/             # Place EUCAST/WHO PDFs + aro_index.tsv here
```

---

## 🗄️ Dataset

### Primary Dataset (`amr_dataset.csv`)
Real-world clinical AMR data with patient risk factors and susceptibility outcomes for **15 antibiotics**:

| Patient Features | Antibiotic Labels |
|---|---|
| Diabetes (0/1) | AMX/AMP, AMC, CZ, FOX, CTX/CRO |
| Hypertension (0/1) | IPM, GEN, AN, Acide nalidixique, ofx |
| Hospital admission before (0/1) | CIP, C, Co-trimoxazole, Furanes, colistine |
| Age, Gender, Month, Infection frequency | — |
| Bacterial species (Souches) | — |

**Supported bacterial species:**
`Acinetobacter baumannii`, `Citrobacter spp`, `Enterobacteria spp`, `Escherichia coli`, `Klebsiella pneumoniae`, `Morganella morganii`, `Proteus mirabilis`, `Pseudomonas aeruginosa`, `Serratia marcescens`

### Clinical Guidelines (optional, for RAG)
Place PDF files (EUCAST, WHO guidelines) in `backend/data/raw_docs/` before running `build_index.py`. Optionally, place `aro_index.tsv` from the **CARD** (Comprehensive Antibiotic Resistance Database) in the same directory for gene-level resistance mechanism data.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- MySQL server running locally (or remotely)
- A free API key from at least one LLM provider (see below)

### 1. Clone the repository

```bash
git clone https://github.com/ayushmanbhatt07/SmartAMR-AI-Based-Antibiotic-Resistance-Treatment-Recommendation.git
cd SmartAMR-AI-Based-Antibiotic-Resistance-Treatment-Recommendation/backend
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the template below into `backend/.env` and fill in your values:

```ini
# ── MySQL Database ──────────────────────────────────────────
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=hackathon_db

# ── JWT Authentication ──────────────────────────────────────
SECRET_KEY=your_random_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# ── LLM API Keys (set at least one) ────────────────────────
# Groq — 14,400 req/day free: https://console.groq.com
GROQ_API_KEY=your_groq_api_key

# Google AI Studio — most generous free tier: https://aistudio.google.com/apikey
GOOGLE_API_KEY=your_google_api_key

# OpenRouter — 200 req/day free: https://openrouter.ai/settings/keys
OPENROUTER_API_KEY=your_openrouter_api_key

# HuggingFace — for embedding model download
HUGGINGFACEHUB_API_TOKEN=your_hf_token
```

> **Note:** The system automatically tries LLM providers in order (Groq → Google → OpenRouter) and retries on rate limits. Set at least one key to enable RAG and chatbot features.

### 5. Create the MySQL database

```sql
CREATE DATABASE hackathon_db;
```

Tables are created automatically on first startup via SQLAlchemy.

### 6. Build the FAISS vector index

This is a **one-time setup step** that embeds the AMR dataset (and optionally clinical PDFs) into a FAISS index used for RAG:

```bash
# From inside the backend/ directory
python scripts/build_index.py
```

Optionally, copy clinical guideline PDFs into `data/raw_docs/` before running this command. The script will embed them automatically.

### 7. Start the server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive Swagger docs: `http://localhost:8000/docs`

---

## 📡 API Reference

All protected endpoints require a **Bearer JWT token** in the `Authorization` header. Obtain one via `/auth/login`.

### 🔐 Authentication

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/signup` | Register a new user |
| `POST` | `/auth/login` | Login and receive a JWT token |

**Signup body:**
```json
{
  "username": "doctor_jane",
  "password": "securepassword"
}
```

**Login** uses OAuth2 form data (`username` + `password`). Returns:
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

---

### 🔬 Prediction

#### `POST /predict/` — Single prediction

**Request body:**
```json
{
  "diabetes": 1,
  "hypertension": 0,
  "hospital_before": 1,
  "infection_freq": 3,
  "age": 65,
  "gender": 0,
  "month": 6,
  "souches": "escherichia coli"
}
```

**Response:**
```json
{
  "prediction": "Resistant",
  "confidence": 0.74,
  "explanation": "E. coli shows strong resistance to beta-lactams based on EUCAST guidelines...",
  "top_features": {
    "num__Age": 0.312,
    "num__Infection_Freq": 0.218,
    "num__Hospital_before": 0.195
  },
  "suggestions": ["Imipenem", "Amikacin"],
  "antibiotic_predictions": {
    "AMX/AMP": "Resistant",
    "IPM": "Susceptible",
    ...
  },
  "antibiotic_confidences": {
    "AMX/AMP": 0.91,
    "IPM": 0.83,
    ...
  }
}
```

#### `POST /predict/batch` — Multi-bacteria batch prediction

Run predictions for multiple bacterial species with the same patient profile in a single call:

```json
{
  "diabetes": 1,
  "hypertension": 0,
  "hospital_before": 1,
  "infection_freq": 3,
  "age": 65,
  "gender": 0,
  "month": 6,
  "souches_list": ["escherichia coli", "klebsiella pneumoniae"]
}
```

**Response:** A `results` dict mapping each bacterium name to its full `PredictionResponse`.

---

### 💬 Chatbot

The chatbot is context-aware — it links to a batch prediction result and maintains full conversation history in MySQL.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/chat/start` | Start a new session with prediction context |
| `POST` | `/chat/message` | Send a follow-up message (requires `session_id`) |
| `GET` | `/chat/sessions` | List all past sessions for the current user |
| `GET` | `/chat/sessions/{id}` | Load a past session's full message history |
| `DELETE` | `/chat/sessions/{id}` | Delete a session and all its messages |

**Start session body:**
```json
{
  "message": "",
  "prediction_context": { /* paste /predict/batch response here */ }
}
```

**Returns** an `opening_message` generated by the LLM summarizing the prediction, plus a `session_id` to use for follow-up messages.

**Follow-up message body:**
```json
{
  "message": "Why is this bacteria resistant to AMX/AMP?",
  "session_id": 42
}
```

---

## 🔄 How the RAG Pipeline Works

```
User Query
    │
    ▼
EnsembleRetriever
    ├── BM25Retriever (40% weight) — keyword-based sparse retrieval
    └── FAISS Retriever (60% weight) — semantic dense retrieval
    │
    ▼
Retrieved context (clinical PDFs + CARD + local dataset statistics)
    │
    ▼
LLM Prompt (PromptTemplate)
    ├── Retrieved guidelines
    ├── Local database stats (live from MySQL)
    ├── Patient case: species, resistance profile, top SHAP features
    └── Strict output format: explanation + suggestion list
    │
    ▼
PydanticOutputParser → AMROutput(explanation, suggestions)
```

**LLM Provider Fallback Order:**
1. Groq (`llama-3.3-70b-versatile`) — fastest, 14,400 req/day free
2. Google AI Studio (`gemini-2.0-flash`) — most generous free tier
3. OpenRouter Gemma (`google/gemma-3-27b-it:free`)
4. OpenRouter Auto-Free (any available free model)

On rate limits (HTTP 429), each provider is retried up to 3 times with a 5-second delay before failing over to the next provider.

---

## 🧠 Model Details

- **Type:** Multi-label classification (15 binary outputs — one per antibiotic)
- **Framework:** Scikit-learn Pipeline (preprocessing + XGBoost estimator)
- **Auto-download:** The model is automatically downloaded from Google Drive on first run via `gdown`. No manual download needed.
- **Input features:** 8 raw features (Diabetes, Hypertension, Hospital_before, Infection_Freq, Age, Gender, Month, Souches). The pipeline handles one-hot encoding of `Souches` internally.
- **Output:** Per-antibiotic Resistant/Susceptible prediction + confidence probability.

---

## 🔍 Explainability (SHAP)

After every prediction, SHAP `TreeExplainer` computes feature importance values for the input row. The top 3 features (by absolute SHAP value) are returned with every prediction response and are also injected into the RAG prompt so the LLM can contextualize its recommendations with patient-specific risk factors.

---

## 🗃️ Database Schema

```
users
  id | username | hashed_password

predictions
  id | user_id | input_data (JSON) | prediction | confidence
     | top_features (JSON) | llm_explanation | suggested_antibiotics (JSON)
     | created_at

chat_sessions
  id | user_id | title | prediction_context (JSON) | created_at

chat_messages
  id | session_id | role (user/assistant) | content | created_at
```

---

## ⚠️ Important Notes

- **`.env` contains real API keys in this repository** — rotate them before making the repo public.
- The FAISS index (`data/faiss_amr_index/`) must be built before the RAG system and chatbot will function. The server starts without it but logs a warning.
- The ML model is not stored in the repo — it is automatically downloaded from Google Drive on first startup.
- All prediction and chat endpoints require a valid JWT token. Obtain one via `/auth/login` first.
- This system is intended for **research and decision-support purposes only** — always consult a qualified physician before any treatment decisions.

---

## 📈 Results & Capabilities

- ✅ Multi-label resistance classification across 15 antibiotics simultaneously
- ✅ Per-antibiotic confidence scores and Resistant/Susceptible labels
- ✅ SHAP-based top risk factor identification per prediction
- ✅ Hybrid retrieval (BM25 + FAISS) over clinical guidelines and local dataset statistics
- ✅ Structured LLM output with strict clinical grounding (no hallucination-prone free generation)
- ✅ Multi-provider LLM fallback with automatic retry on rate limits
- ✅ Stateful chatbot with conversation history persisted in MySQL
- ✅ Batch prediction support for comparing multiple bacteria in one request
- ✅ JWT-based user authentication and per-user data isolation

---

## 📜 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [EUCAST](https://www.eucast.org/) and [WHO](https://www.who.int/) for clinical AMR guidelines
- [CARD (Comprehensive Antibiotic Resistance Database)](https://card.mcmaster.ca/) for resistance mechanism data
- [LangChain](https://langchain.com/) for the RAG and LLM orchestration framework
- [Groq](https://groq.com/), [Google AI Studio](https://aistudio.google.com/), and [OpenRouter](https://openrouter.ai/) for free LLM inference
