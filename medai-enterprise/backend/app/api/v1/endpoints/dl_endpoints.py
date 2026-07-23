from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database.session import get_db
from app.schemas.dl_schemas import NLSQLRequest, NLSQLResponse, DLAnalysisResponse
from app.services.nl_sql_service import nl_sql_service
from app.services.dl_service import dl_service
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/nl-sql", response_model=NLSQLResponse)
async def natural_language_to_sql(
    query_in: NLSQLRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Natural Language to SQL Query Engine (Translates doctor questions into SQL & returns formatted results)."""
    try:
        return await nl_sql_service.execute_nl_query(query_in.query, db)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/deep-learning/analyze", response_model=DLAnalysisResponse)
async def analyze_medical_image(
    modality: str = Form("xray"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Deep Learning Medical Image Analysis (X-Ray, MRI, Skin, Blood Cell)."""
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image file is empty",
        )
    return dl_service.analyze_image(modality=modality, filename=file.filename, image_bytes=image_bytes)
