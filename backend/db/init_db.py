from db.database import engine, Base
from models.user import User  # IMPORTANT: ensures model is registered

def init_db():
    Base.metadata.create_all(bind=engine)