# main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import auth, predict, chat
from dotenv import load_dotenv
from db.init_db import init_db
from core.model_loader import load_model
import logging

logging.basicConfig(level=logging.INFO)
load_dotenv()

app = FastAPI()

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")

# Ensure origin is properly parsed, sometimes users add trailing slashes
if frontend_url.endswith("/"):
    frontend_url = frontend_url[:-1]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


@app.on_event("startup")
def startup_event():
    load_model()
    try:
        from services.langchain_rag import _build_chain
        _build_chain()
        print("RAG chain loaded successfully")
    except Exception as e:
        print(f"[STARTUP] RAG chain not loaded (run build_index.py first): {e}")


app.include_router(auth.router)
app.include_router(predict.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"message": "Backend running 🚀"}


@app.get("/health")
def health_check():
    """
    Lightweight health check endpoint.
    Does NOT require DB, ML model, or external APIs to pass.
    """
    return {"status": "ok"}