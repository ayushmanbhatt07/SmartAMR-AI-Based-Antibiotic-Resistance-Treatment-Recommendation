from fastapi import FastAPI
from routes import auth
from routes import predict

from db.init_db import init_db
from core.model_loader import load_model

app = FastAPI()

# Create tables automatically
init_db()


# Load model at startup
@app.on_event("startup")
def startup_event():
    load_model()


# Register routes
app.include_router(auth.router)
app.include_router(predict.router)


@app.get("/")
def root():
    return {"message": "Backend running 🚀"}