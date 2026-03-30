from db.database import engine, Base
from models.user import User
from models.prediction import Prediction   # ← ADD THIS


def init_db():
    """
    Creates all tables automatically if not present
    """
    Base.metadata.create_all(bind=engine)