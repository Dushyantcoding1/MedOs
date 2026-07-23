import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database.session import get_db
from app.models.medical_record import MedicalRecord
from app.models.user import User, UserRole
from app.schemas.medical_record import MedicalRecordResponse
from app.api.deps import get_current_user, require_roles

router = APIRouter()

UPLOAD_DIR = "artifacts/reports"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=List[MedicalRecordResponse])
async def list_records(
    patient_id: Optional[int] = None,
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List medical records with optional patient or category filters."""
    stmt = select(MedicalRecord)
    if patient_id:
        stmt = stmt.where(MedicalRecord.patient_id == patient_id)
    if category:
        stmt = stmt.where(MedicalRecord.category == category)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/upload", response_model=MedicalRecordResponse, status_code=status.HTTP_201_CREATED)
async def upload_medical_record(
    patient_id: int = Form(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    category: str = Form("general"),
    doctor_id: Optional[int] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload medical report / image and store metadata."""
    saved_file_path = None
    if file:
        file_filename = f"p{patient_id}_{file.filename}"
        file_location = os.path.join(UPLOAD_DIR, file_filename)
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        saved_file_path = file_location

    record = MedicalRecord(
        patient_id=patient_id,
        doctor_id=doctor_id,
        title=title,
        description=description,
        category=category,
        file_path=saved_file_path,
        ai_predictions=None,  # Populated when Deep Learning model runs inference
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/{record_id}", response_model=MedicalRecordResponse)
async def get_record(
    record_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get single medical record."""
    stmt = select(MedicalRecord).where(MedicalRecord.id == record_id)
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medical record not found",
        )
    return record
