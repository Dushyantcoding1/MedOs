from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class MedicationItem(BaseModel):
    drug_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str] = None
    warnings: List[str] = []


class PrescriptionOCRResponse(BaseModel):
    filename: str
    raw_extracted_text: str
    patient_name: Optional[str] = None
    prescribing_doctor: Optional[str] = None
    medications: List[MedicationItem]
    drug_interaction_alerts: List[str]
    disclaimer: str = "OCR extraction requires verification by a licensed pharmacist or physician before dispensing."


class AgentConsultRequest(BaseModel):
    patient_id: Optional[int] = None
    chief_complaint: str
    clinical_notes: str
    lab_results: Optional[str] = None
    imaging_findings: Optional[str] = None


class AgentReport(BaseModel):
    agent_name: str  # "DiagnosisAgent", "RadiologyAgent", "DrugAgent", "LabAgent"
    specialty: str
    findings: str
    recommendation: str


class AgentConsultResponse(BaseModel):
    patient_case_summary: str
    supervisor_synthesis: str
    agent_reports: List[AgentReport]
    consensus_confidence: float  # Percentage (e.g. 96.5%)
    disclaimer: str = "Multi-agent recommendations are for clinical decision support only."


class ReadmissionRisk(BaseModel):
    patient_id: int
    patient_name: str
    risk_score: float  # Percentage (0-100%)
    risk_level: str  # "Low", "Moderate", "High"
    key_factors: List[str]


class AnalyticsDashboardResponse(BaseModel):
    total_patients: int
    active_doctors: int
    scheduled_appointments: int
    bed_occupancy_rate: float  # Percentage
    readmission_risk_alerts: List[ReadmissionRisk]
    disease_trends: Dict[str, int]
