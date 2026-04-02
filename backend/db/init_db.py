# db/init_db.py
from db.database import engine, Base
from models.user import User
from models.prediction import Prediction
from models.chat_history import ChatSession, ChatMessage   # ← added


def init_db():
    Base.metadata.create_all(bind=engine)