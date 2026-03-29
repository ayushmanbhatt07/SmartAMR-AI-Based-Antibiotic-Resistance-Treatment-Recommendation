from fastapi import FastAPI
from routes import auth
from db.init_db import init_db
from core.security import get_current_user
from fastapi import Depends
from models.user import User

app = FastAPI()

# Create tables
init_db()

# Include routes
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "Backend running 🚀"}


@app.get("/protected")
def protected(current_user: User = Depends(get_current_user)):
    return {
        "message": "You are authenticated",
        "user": current_user.username
    }