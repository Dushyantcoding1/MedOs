from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.notification import Notification, NotificationType
from app.services.notification_service import notification_service
from pydantic import BaseModel
from typing import Optional


class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    type: NotificationType
    is_read: bool
    link: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


router = APIRouter()


@router.get("/", response_model=List[NotificationResponse])
async def get_unread_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all unread notifications for the current user."""
    notifs = await notification_service.get_unread(current_user.id, db)
    return [
        NotificationResponse(
            id=n.id, title=n.title, message=n.message,
            type=n.type, is_read=n.is_read, link=n.link,
            created_at=n.created_at.isoformat() if n.created_at else None,
        )
        for n in notifs
    ]


@router.get("/all", response_model=List[NotificationResponse])
async def get_all_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all notifications (read + unread) for the current user."""
    notifs = await notification_service.get_all(current_user.id, db)
    return [
        NotificationResponse(
            id=n.id, title=n.title, message=n.message,
            type=n.type, is_read=n.is_read, link=n.link,
            created_at=n.created_at.isoformat() if n.created_at else None,
        )
        for n in notifs
    ]


@router.post("/{notif_id}/read")
async def mark_notification_read(
    notif_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark a specific notification as read."""
    success = await notification_service.mark_read(notif_id, current_user.id, db)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return {"success": True, "message": "Notification marked as read"}


@router.post("/read-all")
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read for the current user."""
    count = await notification_service.mark_all_read(current_user.id, db)
    return {"success": True, "marked_read": count}
