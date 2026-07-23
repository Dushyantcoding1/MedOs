from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.advanced_ai_schemas import (
    PrescriptionOCRResponse,
    AgentConsultRequest,
    AgentConsultResponse,
    AnalyticsDashboardResponse,
)
from app.services.ocr_service import ocr_service
from app.services.agents_service import multi_agent_system
from app.services.analytics_service import analytics_service
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/ocr/prescription", response_model=PrescriptionOCRResponse)
async def extract_prescription_ocr(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Extract and parse medical prescription text with drug interaction checking."""
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded prescription file is empty",
        )
    return ocr_service.extract_and_parse(filename=file.filename, image_bytes=image_bytes)


@router.post("/agents/consult", response_model=AgentConsultResponse)
async def multi_agent_clinical_consultation(
    req: AgentConsultRequest,
    current_user: User = Depends(get_current_user),
):
    """Run multi-agent clinical consultation team (Diagnosis, Radiology, Drug, Lab agents)."""
    return multi_agent_system.consult(req)


@router.get("/analytics/dashboard", response_model=AnalyticsDashboardResponse)
async def get_hospital_analytics_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get predictive analytics dashboard metrics (Readmission risk, Bed occupancy, Disease trends)."""
    return await analytics_service.get_dashboard_metrics(db)
