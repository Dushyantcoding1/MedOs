from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from app.api.deps import get_current_user
from app.models.user import User
from app.services.ecg_service import ecg_service
from app.schemas.dl_schemas import DLAnalysisResponse

router = APIRouter()


@router.post("/analyze", response_model=DLAnalysisResponse)
async def analyze_ecg(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """
    Analyze uploaded ECG signal file.
    Supports: .dat (MIT-BIH binary), .csv (signal columns), .wav.
    Returns: rhythm classification, confidence, and clinical recommendations.
    """
    signal_bytes = await file.read()
    if not signal_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded ECG file is empty")
    return ecg_service.analyze_ecg(filename=file.filename or "ecg.dat", signal_bytes=signal_bytes)
