from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.session import get_db
from app.api.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.services.dashboard_service import dashboard_service

router = APIRouter()


@router.get("/doctor")
async def get_doctor_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.doctor, UserRole.admin])),
):
    """Doctor dashboard: today's patients, upcoming appointments, AI usage, critical cases."""
    # Find the doctor profile for this user
    stmt = select(Doctor).where(Doctor.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor profile not found for this user. Please create a doctor profile first.",
        )

    return await dashboard_service.get_doctor_dashboard(doctor.id, db)


@router.get("/admin")
async def get_admin_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """Admin dashboard: system-wide statistics, AI usage, disease trends, revenue."""
    return await dashboard_service.get_admin_dashboard(db)


@router.get("/patient")
async def get_patient_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Patient dashboard: appointments, medical records, AI health summary."""
    stmt = select(Patient).where(Patient.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient profile not found for this user.",
        )

    return await dashboard_service.get_patient_dashboard(patient.id, current_user.id, db)
