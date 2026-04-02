from typing import Dict, List, Literal

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    diabetes: int = Field(..., ge=0, le=1)
    hypertension: int = Field(..., ge=0, le=1)
    hospital_before: int = Field(..., ge=0, le=1)
    age: int = Field(..., ge=0, le=120)
    gender: Literal[0, 1]
    month: int = Field(..., ge=1, le=12)
    infection_freq: int = Field(..., ge=0, le=50)
    souches: str


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    explanation: str
    top_features: Dict[str, float]
    suggestions: List[str]
    antibiotic_predictions: Dict[str, str] = Field(default_factory=dict)
    antibiotic_confidences: Dict[str, float] = Field(default_factory=dict)