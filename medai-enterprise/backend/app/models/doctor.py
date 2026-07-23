from sqlalchemy import Column, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.base import Base


class Doctor(Base):
    __tablename__ = "doctors"

    user_id = Column(ForeignKey("users.id"), unique=True, nullable=False)
    specialization = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    license_number = Column(String(50), unique=True, nullable=False)
    qualification = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    contact_number = Column(String(20), nullable=True)

    user = relationship("User", backref="doctor_profile")
    appointments = relationship("Appointment", back_populates="doctor")
