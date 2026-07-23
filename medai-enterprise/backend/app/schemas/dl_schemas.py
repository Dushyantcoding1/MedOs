from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class NLSQLRequest(BaseModel):
    query: str  # e.g., "Show all patients with blood type O+"


class NLSQLResponse(BaseModel):
    natural_query: str
    generated_sql: str
    columns: List[str]
    results: List[Dict[str, Any]]
    execution_status: str = "success"


class DiagnosticFinding(BaseModel):
    condition: str
    confidence: float  # Percentage (e.g. 94.5%)
    severity: str  # "Low", "Moderate", "High", "Critical"
    recommendation: str


class DLAnalysisResponse(BaseModel):
    modality: str  # "xray", "mri", "skin", "blood_cell"
    filename: str
    primary_diagnosis: str
    confidence: float
    all_findings: List[DiagnosticFinding]
    heatmap_generated: bool
    heatmap_summary: str
    disclaimer: str = "AI predictions require clinical correlation by a licensed radiologist/physician."
