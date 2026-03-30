# schemas/prediction.py

from pydantic import BaseModel, Field
from typing import Literal


class PredictionRequest(BaseModel):
    """
    Input schema for prediction
    Pydantic validates incoming JSON
    """

    diabetes: int = Field(..., ge=0, le=1)
    hypertension: int = Field(..., ge=0, le=1)
    hospital_before: int = Field(..., ge=0, le=1)

    age: int = Field(..., ge=0, le=120)

    gender: Literal[0, 1]   # 0 = Female, 1 = Male

    month: int = Field(..., ge=1, le=12)

    infection_freq: int = Field(..., ge=0, le=50)

    souches: str


class PredictionResponse(BaseModel):
    """
    Response schema
    """

    prediction: str
    confidence: float