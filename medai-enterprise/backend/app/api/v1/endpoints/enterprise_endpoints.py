from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database.session import get_db
from app.models.audit_log import AuditLog
from app.services.reports_service import reports_service
from app.api.deps import get_current_user, require_roles
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/export-pdf/{record_id}")
async def export_clinical_report_pdf(
    record_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export formatted clinical diagnostic report (HTML/PDF format)."""
    html_content = await reports_service.generate_clinical_report_html(record_id, db)
    client_ip = request.client.host if request.client else "unknown"
    await reports_service.log_event(
        action="EXPORT_PDF_REPORT",
        resource=f"medical_record:{record_id}",
        details={"exported_by": current_user.email},
        user_id=current_user.id,
        ip_address=client_ip,
        db=db,
    )
    return Response(content=html_content, media_type="text/html")


@router.get("/audit-logs")
async def list_audit_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.admin])),
):
    """List HIPAA security audit log entries (Admin only)."""
    stmt = select(AuditLog).order_by(AuditLog.id.desc()).limit(50)
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return logs
