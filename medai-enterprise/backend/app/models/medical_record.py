from sqlalchemy import Column, String, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    patient_id = Column(ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(ForeignKey("doctors.id"), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False, default="general")  # e.g., xray, mri, blood_work, lab_report
    file_path = Column(String(512), nullable=True)
    ai_predictions = Column(JSON, nullable=True)  # Store ML/DL prediction outputs, heatmaps metadata

    patient = relationship("Patient", back_populates="records")
    doctor = relationship("Doctor", backref="medical_records")
