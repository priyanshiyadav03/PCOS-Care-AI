from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict

from services.model_b_service import (
    predict_pcos,
    explain_prediction,
    get_metadata
)

router = APIRouter(
    prefix="/api/model-b",
    tags=["Model B - Clinical Screening"]
)


class PredictionRequest(BaseModel):
    input_data: Dict[str, float]
    model_key: str = "b2_random_forest"


class ExplanationRequest(BaseModel):
    input_data: Dict[str, float]


# Model information
@router.get("/metadata")
def metadata():
    return get_metadata()


# Prediction endpoint
@router.post("/predict")
def predict(request: PredictionRequest):

    try:
        return predict_pcos(
            request.input_data,
            request.model_key
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# SHAP explanation endpoint
@router.post("/explain")
def explain(request: ExplanationRequest):

    try:
        return explain_prediction(
            request.input_data
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )