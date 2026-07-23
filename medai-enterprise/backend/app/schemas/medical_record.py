from pydantic import BaseModel
from typing import Optional, Dict, Any


class MedicalRecordCreate(BaseModel):
    patient_id: int
    doctor_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    category: str = "general"


class MedicalRecordResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    category: str
    file_path: Optional[str] = None
    ai_predictions: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True
