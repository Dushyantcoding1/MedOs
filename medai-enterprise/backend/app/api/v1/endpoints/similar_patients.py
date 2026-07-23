from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.services.similar_patient_service import similar_patient_service

router = APIRouter()


@router.get("/{patient_id}")
async def find_similar_patients(
    patient_id: int,
    top_k: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Find clinically similar patients to the specified patient using vector embedding cosine similarity.
    Returns top-K most similar cases ranked by similarity score.
    """
    return await similar_patient_service.find_similar(patient_id, db, top_k=top_k)
