from sqlalchemy import Column, String, Boolean, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from app.database.base import Base
import enum


class NotificationType(str, enum.Enum):
    appointment = "appointment"
    report_uploaded = "report_uploaded"
    ai_alert = "ai_alert"
    medication_reminder = "medication_reminder"
    system = "system"
    critical = "critical"


class Notification(Base):
    __tablename__ = "notifications"

    user_id = Column(ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(Enum(NotificationType), default=NotificationType.system, nullable=False)
    is_read = Column(Boolean, default=False)
    link = Column(String(512), nullable=True)  # e.g. /patients/42, /records/7

    user = relationship("User", backref="notifications")
