SmartAMR: AI-Based Antibiotic Resistance & Treatment Recommendation
## 📌 Overview
Antimicrobial Resistance (AMR) is a growing global health concern where bacteria become resistant to antibiotics, making infections harder to treat.

This project aims to build a machine learning model that predicts whether a bacterial isolate is resistant or susceptible to multiple antibiotics. Additionally, the project explores key features influencing resistance using SHAP, suggests potential treatment strategies via a Retrieval-Augmented Generation (RAG) system, and features an interactive clinical chatbot with session memory.

---

## 🎯 Objectives
- Predict antibiotic resistance using structured biological and patient data
- Analyze resistance patterns across bacterial strains with batch prediction capabilities
- Identify important features influencing resistance
- Suggest alternative antibiotics for effective treatment using clinical guidelines via RAG
- Provide an interactive, context-aware chatbot for clinical decision support

---

## 📊 Datasets Used

### 1. Primary Dataset
- Local AMR Clinical Dataset (`amr_dataset.csv`)
- Contains patient risk factors (Diabetes, Age, etc.), bacterial isolates, and susceptibility outcomes across 15 antibiotics.

### 2. Clinical Guidelines (Vector DB)
- EUCAST and WHO clinical guideline PDFs
- Used for RAG to provide accurate antibiotic suggestions based on medical literature.

### 3. Optional Dataset
- CARD (Comprehensive Antibiotic Resistance Database)
- Used for gene-level insights (`aro_index.tsv`) into resistance mechanisms.

---

## ⚙️ Tech Stack
- Python & FastAPI
- Pandas, NumPy
- Scikit-learn
- SQLAlchemy (Database Management)
- SHAP (for explainability)
- LangChain & HuggingFace Embeddings (RAG & LLM Integration)
- FAISS & BM25 (Vector Database & Retrieval)
- OpenAI API (via Groq, OpenRouter, Google AI Studio)

---

## 🧪 Methodology

1. Model Building & Prediction
   - Multi-output classification for 15 antibiotics
   - Batch prediction support for multiple bacteria

2. Feature Importance & Analytics
   - Using SHAP to identify key risk factors (e.g., Age, Infection Freq)
   - Querying historical local database records to compare predictions with past trends

3. Retrieval-Augmented Generation (RAG)
   - Building a FAISS vector index from PDFs and CARD databases
   - Injecting clinical guidelines into LLM prompts using an Ensemble Retriever

4. Context-Aware Chatbot
   - Clinical assistant chatbot linking chat sessions to prediction contexts
   - Persistent chat sessions stored in a SQL database

---

## 📈 Results
- Achieved accurate multi-label classification of resistance patterns across 15 antibiotics
- Identified key features contributing to resistance
- Built a robust system (with LLM fallback) to assist in antibiotic selection
- Integrated an intelligent clinical chatbot with session memory linked to patient predictions

---

## 💊 Decision Support & Chatbot
The backend integrates a powerful RAG system that reads clinical guidelines and auto-suggests effective antibiotics based **strictly** on the retrieved literature. 
Users can interact with a specialized AMR chatbot to dive deeper into patient profiles, historical stats, and treatment options.
