# models/prediction.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from db.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"))
    input_data = Column(JSON)
    prediction = Column(String(50))
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    top_features          = Column(JSON)
    llm_explanation       = Column(Text, nullable=True)
    suggested_antibiotics = Column(JSON)

    user = relationship("User")