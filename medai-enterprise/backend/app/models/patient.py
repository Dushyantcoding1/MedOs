from sqlalchemy import Column, String, Date, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.base import Base
import enum


class Gender(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class Patient(Base):
    __tablename__ = "patients"

    user_id = Column(ForeignKey("users.id"), unique=True, nullable=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(Enum(Gender), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    blood_type = Column(String(5), nullable=True)
    emergency_contact = Column(String(255), nullable=True)

    user = relationship("User", backref="patient_profile")
    records = relationship("MedicalRecord", back_populates="patient")
