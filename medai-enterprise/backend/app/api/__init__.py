from app.api.v1 import (
    auth,
    patients,
    doctors,
    appointments,
    records,
    ai,
    dl_endpoints,
    advanced_ai_endpoints,
    enterprise_endpoints,
)
from fastapi import APIRouter

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(patients.router, prefix="/patients", tags=["Patients"])
router.include_router(doctors.router, prefix="/doctors", tags=["Doctors"])
router.include_router(appointments.router, prefix="/appointments", tags=["Appointments"])
router.include_router(records.router, prefix="/records", tags=["Medical Records"])
router.include_router(ai.router, prefix="/ai", tags=["Medical AI & RAG Engine"])
router.include_router(dl_endpoints.router, prefix="/dl", tags=["NL-to-SQL & Deep Learning"])
router.include_router(advanced_ai_endpoints.router, prefix="/ai", tags=["Medical OCR, Multi-Agent System & Analytics"])
router.include_router(enterprise_endpoints.router, prefix="/enterprise", tags=["Enterprise Features & Audit Logs"])
