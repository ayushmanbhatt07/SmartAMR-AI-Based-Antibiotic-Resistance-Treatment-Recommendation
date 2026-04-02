# routes/predict.py
import pandas as pd
from typing import List, Literal
from pydantic import BaseModel
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.explainability import get_top_features
from core.model_loader import load_model
from core.security import get_current_user
from db.database import get_db
from models.prediction import Prediction
from models.user import User
from schemas.prediction import PredictionRequest, PredictionResponse
from services.sql_stats import get_historical_stats

router = APIRouter(prefix="/predict", tags=["Predict"])

# ── Exact antibiotic column order from amr_dataset.csv ───────────────────────
ANTIBIOTIC_LABELS = [
    "AMX/AMP",
    "AMC",
    "CZ",
    "FOX",
    "CTX/CRO",
    "IPM",
    "GEN",
    "AN",
    "Acide nalidixique",
    "ofx",
    "CIP",
    "C",
    "Co-trimoxazole",
    "Furanes",
    "colistine",
]


def _build_input_df(request: PredictionRequest) -> pd.DataFrame:
    """
    Constructs the feature vector for the model.
    The scikit-learn pipeline handles the one-hot encoding internally,
    so we pass the raw 'Souches' and 'Month' columns.
    """
    row = {
        "Diabetes":        float(request.diabetes),
        "Hypertension":    float(request.hypertension),
        "Hospital_before": float(request.hospital_before),
        "Infection_Freq":  float(request.infection_freq),
        "Age":             float(request.age),
        "Gender":          float(request.gender),
        "Month":           float(request.month),
        "Souches":         request.souches,
    }

    return pd.DataFrame([row])


def _summarize_model_output(model, input_df: pd.DataFrame):
    """
    Converts raw multi-label model output into human-readable dicts.
    Returns overall prediction, confidence, RAG string, per-antibiotic maps.
    """
    raw_prediction = model.predict(input_df)[0]

    # Safely convert to plain Python list of ints
    prediction_values = (
        raw_prediction.tolist()
        if hasattr(raw_prediction, "tolist")
        else list(raw_prediction)
    )
    prediction_values = [int(v) for v in prediction_values]

    # Use exact labels if count matches, else fallback numbering
    labels = (
        ANTIBIOTIC_LABELS
        if len(prediction_values) == len(ANTIBIOTIC_LABELS)
        else [f"Antibiotic_{i + 1}" for i in range(len(prediction_values))]
    )

    # Per-antibiotic prediction labels
    antibiotic_predictions = {
        ab: ("Resistant" if val == 1 else "Susceptible")
        for ab, val in zip(labels, prediction_values)
    }

    # Per-antibiotic confidence scores
    antibiotic_confidences = {}
    probability_sets = model.predict_proba(input_df)

    if isinstance(probability_sets, list):
        for idx, ab in enumerate(labels):
            if idx >= len(probability_sets):
                break
            class_probs = probability_sets[idx][0]
            # class_probs[1] = P(Resistant), class_probs[0] = P(Susceptible)
            if len(class_probs) > 1:
                resistant_prob = float(class_probs[1])
            else:
                resistant_prob = float(class_probs[0])

            predicted_label = antibiotic_predictions[ab]
            confidence = (
                resistant_prob
                if predicted_label == "Resistant"
                else 1.0 - resistant_prob
            )
            antibiotic_confidences[ab] = round(confidence, 4)

    # Overall summary
    resistant_list   = [ab for ab, lbl in antibiotic_predictions.items() if lbl == "Resistant"]
    susceptible_list = [ab for ab, lbl in antibiotic_predictions.items() if lbl == "Susceptible"]

    overall_prediction = (
        "Resistant"
        if len(resistant_list) >= len(susceptible_list)
        else "Susceptible"
    )
    overall_confidence = (
        round(sum(antibiotic_confidences.values()) / len(antibiotic_confidences), 4)
        if antibiotic_confidences
        else 0.0
    )

    # Human-readable string passed to RAG
    rag_prediction = (
        f"Overall: {overall_prediction}. "
        f"Resistant to: {', '.join(resistant_list) if resistant_list else 'none'}. "
        f"Susceptible to: {', '.join(susceptible_list) if susceptible_list else 'none'}."
    )

    return (
        overall_prediction,
        overall_confidence,
        rag_prediction,
        antibiotic_predictions,
        antibiotic_confidences,
    )


@router.post("/", response_model=PredictionResponse)
def predict(
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Build correct feature vector (one-hot encoded Souches)
    input_df = _build_input_df(request)

    # Store human-readable version in DB (not the one-hot expanded version)
    input_dict = {
        "Diabetes":        request.diabetes,
        "Hypertension":    request.hypertension,
        "Hospital_before": request.hospital_before,
        "Age":             request.age,
        "Gender":          request.gender,
        "month":           request.month,
        "Infection_Freq":  request.infection_freq,
        "Souches":         request.souches,
    }

    # 2. ML prediction
    model = load_model()
    (
        prediction,
        confidence,
        rag_prediction,
        antibiotic_predictions,
        antibiotic_confidences,
    ) = _summarize_model_output(model, input_df)

    # 3. SHAP
    top_features = get_top_features(input_df)

    # 4. SQL live stats
    local_stats = get_historical_stats(souches=request.souches)

    # 5. LangChain RAG
    try:
        from services.langchain_rag import generate_suggestions

        rag_out     = generate_suggestions(
            species=request.souches,
            prediction=rag_prediction,
            top_features=top_features,
            local_stats=local_stats,
        )
        explanation = rag_out.explanation
        suggestions = rag_out.suggestions
    except Exception as e:
        print(f"[RAG ERROR] {e}")
        explanation = "Clinical explanation unavailable. Please consult guidelines."
        suggestions = []

    # 6. Save to DB
    entry = Prediction(
        user_id=current_user.id,
        input_data=input_dict,
        prediction=prediction,
        confidence=confidence,
        top_features=top_features,
        llm_explanation=explanation,
        suggested_antibiotics=suggestions,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    # 7. Return full response
    return PredictionResponse(
        prediction=prediction,
        confidence=confidence,
        explanation=explanation,
        top_features=top_features,
        suggestions=suggestions,
        antibiotic_predictions=antibiotic_predictions,
        antibiotic_confidences=antibiotic_confidences,
    )


# ── Batch Prediction ──────────────────────────────────────────────────────────

class BatchPredictionRequest(BaseModel):
    """
    Request for batch predictions. All patient data is shared,
    but predictions are run for a list of bacteria.
    """
    diabetes: bool
    hypertension: bool
    hospital_before: bool
    infection_freq: int
    age: int
    gender: Literal[0, 1]
    month: int
    souches_list: List[str]


class BatchPredictionResponse(BaseModel):
    """
    Returns a dictionary mapping each bacterium to its full prediction result.
    """
    results: dict[str, PredictionResponse]


@router.post("/batch", response_model=BatchPredictionResponse, tags=["Predict"])
def predict_batch(
    request: BatchPredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Run predictions for multiple bacteria for the same patient profile.
    """
    all_results = {}
    model = load_model()

    for souche in request.souches_list:
        # Create a single PredictionRequest for the existing logic to use
        single_request = PredictionRequest(
            diabetes=request.diabetes,
            hypertension=request.hypertension,
            hospital_before=request.hospital_before,
            infection_freq=request.infection_freq,
            age=request.age,
            gender=request.gender,
            month=request.month,
            souches=souche,
        )

        # This logic is duplicated from the /predict endpoint for each bacterium
        input_df = _build_input_df(single_request)
        input_dict = {
            "Diabetes":        single_request.diabetes,
            "Hypertension":    single_request.hypertension,
            "Hospital_before": single_request.hospital_before,
            "Age":             single_request.age,
            "Gender":          single_request.gender,
            "month":           single_request.month,
            "Infection_Freq":  single_request.infection_freq,
            "Souches":         single_request.souches,
        }

        (pred, conf, rag_pred, ab_preds, ab_confs) = _summarize_model_output(model, input_df)
        top_features = get_top_features(input_df)
        local_stats = get_historical_stats(souches=single_request.souches)

        try:
            from services.langchain_rag import generate_suggestions
            rag_out = generate_suggestions(
                species=single_request.souches,
                prediction=rag_pred,
                top_features=top_features,
                local_stats=local_stats,
            )
            explanation = rag_out.explanation
            suggestions = rag_out.suggestions
        except Exception as e:
            print(f"[RAG BATCH ERROR] for {souche}: {e}")
            explanation = "Clinical explanation unavailable. Please consult guidelines."
            suggestions = []

        # Save each prediction to the database
        entry = Prediction(
            user_id=current_user.id, input_data=input_dict, prediction=pred,
            confidence=conf, top_features=top_features, llm_explanation=explanation,
            suggested_antibiotics=suggestions,
        )
        db.add(entry)
        db.commit()

        # Assemble the response for this bacterium
        all_results[souche] = PredictionResponse(
            prediction=pred, confidence=conf, explanation=explanation,
            top_features=top_features, suggestions=suggestions,
            antibiotic_predictions=ab_preds, antibiotic_confidences=ab_confs,
        )

    return BatchPredictionResponse(results=all_results)