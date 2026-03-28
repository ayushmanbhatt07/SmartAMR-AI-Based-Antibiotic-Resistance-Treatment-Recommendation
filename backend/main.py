from fastapi import FastAPI
from routes import auth
from db.init_db import init_db

app = FastAPI()

# Create tables
init_db()

# Include routes
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "Backend running 🚀"}