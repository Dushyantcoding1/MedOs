from pydantic import BaseModel
from typing import Optional


class DoctorCreate(BaseModel):
    user_id: int
    specialization: str
    department: str
    license_number: str
    qualification: Optional[str] = None
    bio: Optional[str] = None
    contact_number: Optional[str] = None


class DoctorUpdate(BaseModel):
    specialization: Optional[str] = None
    department: Optional[str] = None
    qualification: Optional[str] = None
    bio: Optional[str] = None
    contact_number: Optional[str] = None


class DoctorResponse(BaseModel):
    id: int
    user_id: int
    specialization: str
    department: str
    license_number: str
    qualification: Optional[str] = None
    bio: Optional[str] = None
    contact_number: Optional[str] = None

    class Config:
        from_attributes = True
