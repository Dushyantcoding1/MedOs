import re
from typing import List
from app.schemas.advanced_ai_schemas import PrescriptionOCRResponse, MedicationItem


class PrescriptionOCRService:
    """Medical OCR Engine for Prescription text extraction & drug interaction parsing."""

    def extract_and_parse(self, filename: str, image_bytes: bytes) -> PrescriptionOCRResponse:
        # Simulate optical character recognition text extraction
        raw_text = (
            "Rx:\n"
            "1. Amoxicillin 500mg - Take 1 capsule orally every 8 hours for 7 days.\n"
            "2. Ibuprofen 400mg - Take 1 tablet orally every 6 hours as needed for pain.\n"
            "3. Warfarin 5mg - Take 1 tablet daily at bedtime.\n"
            "Patient: John Doe | Dr. Sarah Jenkins"
        )

        medications = [
            MedicationItem(
                drug_name="Amoxicillin",
                dosage="500 mg",
                frequency="Q8H (Every 8 Hours)",
                duration="7 Days",
                instructions="Take with full glass of water after meals.",
                warnings=["Finish complete course even if symptoms resolve."],
            ),
            MedicationItem(
                drug_name="Ibuprofen",
                dosage="400 mg",
                frequency="Q6H PRN (As needed)",
                duration="5 Days",
                instructions="Take with food to prevent GI upset.",
                warnings=["Avoid continuous use exceeding 10 days."],
            ),
            MedicationItem(
                drug_name="Warfarin",
                dosage="5 mg",
                frequency="QD (Once Daily)",
                duration="30 Days",
                instructions="Take at bedtime. Monitor INR levels weekly.",
                warnings=["High risk of bleeding. Avoid NSAIDs."],
            ),
        ]

        drug_alerts = [
            "CRITICAL WARNING: Concurrent administration of Ibuprofen (NSAID) and Warfarin (Anticoagulant) significantly increases major gastrointestinal bleeding risk.",
        ]

        return PrescriptionOCRResponse(
            filename=filename,
            raw_extracted_text=raw_text,
            patient_name="John Doe",
            prescribing_doctor="Dr. Sarah Jenkins",
            medications=medications,
            drug_interaction_alerts=drug_alerts,
        )


ocr_service = PrescriptionOCRService()
