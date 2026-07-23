from sqlalchemy import Column, String, ForeignKey, Text, JSON
from app.database.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    user_id = Column(ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)  # e.g., USER_LOGIN, VIEW_RECORD, AI_DIAGNOSIS
    resource = Column(String(255), nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
