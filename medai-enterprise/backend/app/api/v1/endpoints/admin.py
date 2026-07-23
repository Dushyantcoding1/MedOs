from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel

from app.database.session import get_db
from app.api.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.doctor import Doctor
from app.models.patient import Patient

router = APIRouter()


class RoleUpdateRequest(BaseModel):
    role: UserRole


class DeactivateRequest(BaseModel):
    reason: str = "Admin action"


@router.get("/users")
async def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    role: UserRole = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """List all users in the system (Admin only). Filter by role optional."""
    stmt = select(User).offset(skip).limit(limit)
    if role:
        stmt = stmt.where(User.role == role)
    result = await db.execute(stmt)
    users = result.scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role.value,
            "is_active": u.is_active,
            "is_verified": u.is_verified,
            "phone": u.phone,
        }
        for u in users
    ]


@router.put("/users/{user_id}/role")
async def change_user_role(
    user_id: int,
    req: RoleUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """Change a user's role (Admin only)."""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    old_role = user.role.value
    user.role = req.role
    db.add(user)
    await db.commit()
    return {"success": True, "user_id": user_id, "old_role": old_role, "new_role": req.role.value}


@router.put("/users/{user_id}/deactivate")
async def deactivate_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """Deactivate a user account (Admin only). User cannot login while deactivated."""
    if user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate your own account")
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = False
    db.add(user)
    await db.commit()
    return {"success": True, "user_id": user_id, "message": f"User '{user.email}' has been deactivated."}


@router.put("/users/{user_id}/activate")
async def activate_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """Reactivate a deactivated user account (Admin only)."""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = True
    db.add(user)
    await db.commit()
    return {"success": True, "user_id": user_id, "message": f"User '{user.email}' has been activated."}


@router.get("/stats")
async def get_system_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """Get system-wide statistics for admin panel overview."""
    from sqlalchemy import func
    from app.models.appointment import Appointment
    from app.models.medical_record import MedicalRecord
    from app.models.audit_log import AuditLog

    users = (await db.execute(select(func.count(User.id)))).scalar() or 0
    patients = (await db.execute(select(func.count(Patient.id)))).scalar() or 0
    doctors = (await db.execute(select(func.count(Doctor.id)))).scalar() or 0
    appointments = (await db.execute(select(func.count(Appointment.id)))).scalar() or 0
    records = (await db.execute(select(func.count(MedicalRecord.id)))).scalar() or 0
    audit_logs = (await db.execute(select(func.count(AuditLog.id)))).scalar() or 0

    role_counts = {}
    for role in UserRole:
        count = (await db.execute(select(func.count(User.id)).where(User.role == role))).scalar() or 0
        role_counts[role.value] = count

    return {
        "total_users": users,
        "total_patients": patients,
        "total_doctors": doctors,
        "total_appointments": appointments,
        "total_records": records,
        "total_audit_logs": audit_logs,
        "users_by_role": role_counts,
    }


@router.get("/ai-settings")
async def get_ai_settings(
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """View current AI configuration settings (Admin only)."""
    from app.core.config import settings
    return {
        "openai_configured": bool(settings.OPENAI_API_KEY and not str(settings.OPENAI_API_KEY).startswith("change-me")),
        "debug_mode": settings.DEBUG,
        "jwt_expiry_minutes": settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        "refresh_token_days": settings.REFRESH_TOKEN_EXPIRE_DAYS,
        "allowed_origins": settings.ALLOWED_ORIGINS,
        "ai_modules": {
            "chatbot": "OpenAI GPT-3.5-Turbo (online) / Clinical Reasoning Engine (offline)",
            "rag": "TF-IDF Vector Store + LLM Augmentation",
            "nl_sql": "Pattern-based NL→SQL with security guardrails",
            "image_analysis": "PyTorch ResNet-18 (with .pt model files) / Clinical mock fallback",
            "multi_agent": "Diagnosis + Radiology + Drug + Lab + Supervisor agents",
            "risk_prediction": "Evidence-based clinical scoring algorithms",
            "ecg": "1D-CNN (with ecg_model.pt) / qSOFA clinical fallback",
            "voice": "Google Web Speech API / Demo fallback",
            "knowledge_graph": "Hardcoded medical KG (5 diseases) + JSON extensible",
        }
    }
