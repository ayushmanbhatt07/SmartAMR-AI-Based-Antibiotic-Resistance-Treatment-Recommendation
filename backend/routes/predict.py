# routes/predict.py

from xml.parsers.expat import model

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import pandas as pd

from db.database import get_db
from core.security import get_current_user
from models.user import User
from models.prediction import Prediction

from schemas.prediction import PredictionRequest, PredictionResponse
from core.model_loader import load_model

router = APIRouter(
    prefix="/predict",
    tags=["Prediction"]
)


@router.post("/", response_model=PredictionResponse)
def predict(
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Predict antibiotic resistance
    """

    # Convert request to DataFrame (IMPORTANT for sklearn pipeline)
    input_df = pd.DataFrame([{
        "Diabetes": request.diabetes,
        "Hypertension": request.hypertension,
        "Hospital_before": request.hospital_before,
        "Age": request.age,
        "Gender": request.gender,
        "Month": request.month,
        "Infection_Freq": request.infection_freq,
        "Souches": request.souches
    }])

    model = load_model()
    prediction = model.predict(input_df)[0]

    # Model confidence
    confidence = model.predict_proba(input_df)[0].max()

    # Store prediction in DB
    prediction_entry = Prediction(
        user_id=current_user.id,
        input_data=input_df.to_dict(orient="records")[0],
        prediction=str(prediction),
        confidence=float(confidence)
    )

    db.add(prediction_entry)
    db.commit()

    return {
        "prediction": str(prediction),
        "confidence": float(confidence)
    }