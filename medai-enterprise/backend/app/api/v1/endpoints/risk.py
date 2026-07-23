from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User
from app.services.risk_prediction_service import (
    risk_service,
    DiabetesRiskInput, HeartRiskInput, ReadmissionRiskInput,
    SepsisRiskInput, StrokeRiskInput
)

router = APIRouter()


@router.post("/diabetes")
async def predict_diabetes_risk(
    inp: DiabetesRiskInput,
    current_user: User = Depends(get_current_user),
):
    """Predict Type 2 Diabetes risk using ADA/Pima-inspired scoring algorithm."""
    return risk_service.predict_diabetes(inp)


@router.post("/heart")
async def predict_heart_disease_risk(
    inp: HeartRiskInput,
    current_user: User = Depends(get_current_user),
):
    """Predict coronary artery disease risk using Cleveland Heart Disease-inspired scoring."""
    return risk_service.predict_heart_disease(inp)


@router.post("/readmission")
async def predict_readmission_risk(
    inp: ReadmissionRiskInput,
    current_user: User = Depends(get_current_user),
):
    """Predict 30-day hospital readmission risk using HOSPITAL score-inspired algorithm."""
    return risk_service.predict_readmission(inp)


@router.post("/sepsis")
async def predict_sepsis_risk(
    inp: SepsisRiskInput,
    current_user: User = Depends(get_current_user),
):
    """Predict sepsis risk using qSOFA (quick Sequential Organ Failure Assessment) criteria."""
    return risk_service.predict_sepsis(inp)


@router.post("/stroke")
async def predict_stroke_risk(
    inp: StrokeRiskInput,
    current_user: User = Depends(get_current_user),
):
    """Predict stroke/cerebrovascular event risk using CHA2DS2-VASc inspired scoring."""
    return risk_service.predict_stroke(inp)
