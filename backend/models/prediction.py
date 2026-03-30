# models/prediction.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from db.database import Base


class Prediction(Base):
    """
    Prediction table to store:
    - User who made prediction
    - Input features
    - Model output
    - Confidence score
    - Timestamp
    """

    __tablename__ = "predictions"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Foreign Key → users table
    user_id = Column(Integer, ForeignKey("users.id"))

    # Store input features as JSON
    input_data = Column(JSON)

    # Model prediction output
    prediction = Column(String(50))

    # Model confidence score
    confidence = Column(Float)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship with user table
    user = relationship("User")