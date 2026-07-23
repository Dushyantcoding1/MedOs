from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.notification import Notification, NotificationType
from app.models.user import User


class NotificationService:
    """Notification management service for Module 21."""

    async def create(
        self,
        user_id: int,
        title: str,
        message: str,
        notif_type: NotificationType = NotificationType.system,
        link: Optional[str] = None,
        db: AsyncSession = None,
    ) -> Notification:
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=notif_type,
            link=link,
            is_read=False,
        )
        db.add(notif)
        await db.commit()
        await db.refresh(notif)
        return notif

    async def get_unread(self, user_id: int, db: AsyncSession) -> List[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id, Notification.is_read == False)
            .order_by(Notification.id.desc())
            .limit(20)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get_all(self, user_id: int, db: AsyncSession, limit: int = 50) -> List[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.id.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def mark_read(self, notif_id: int, user_id: int, db: AsyncSession) -> bool:
        stmt = select(Notification).where(
            Notification.id == notif_id,
            Notification.user_id == user_id,
        )
        result = await db.execute(stmt)
        notif = result.scalar_one_or_none()
        if not notif:
            return False
        notif.is_read = True
        db.add(notif)
        await db.commit()
        return True

    async def mark_all_read(self, user_id: int, db: AsyncSession) -> int:
        stmt = select(Notification).where(
            Notification.user_id == user_id,
            Notification.is_read == False,
        )
        result = await db.execute(stmt)
        notifs = result.scalars().all()
        for n in notifs:
            n.is_read = True
            db.add(n)
        await db.commit()
        return len(notifs)


notification_service = NotificationService()
