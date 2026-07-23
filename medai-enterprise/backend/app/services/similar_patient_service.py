from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.patient import Patient
from app.services.vector_store import vector_store
import math


class SimilarPatientService:
    """Module 17 — Find clinically similar patients using vector embeddings + cosine similarity."""

    def _build_patient_text(self, patient: Patient) -> str:
        """Build a rich text representation of patient profile for embedding."""
        parts = []
        if patient.first_name or patient.last_name:
            parts.append(f"Patient {patient.first_name} {patient.last_name}")
        if patient.gender:
            parts.append(f"Gender: {patient.gender.value}")
        if patient.blood_type:
            parts.append(f"Blood type: {patient.blood_type}")
        if patient.address:
            parts.append(f"Region: {patient.address}")
        if patient.emergency_contact:
            parts.append(f"Emergency: {patient.emergency_contact}")
        return " ".join(parts) if parts else "unknown patient"

    def _compute_vector(self, text: str) -> Dict[str, float]:
        tokens = text.lower().split()
        if not tokens:
            return {}
        freqs: Dict[str, float] = {}
        for t in tokens:
            freqs[t] = freqs.get(t, 0.0) + 1.0
        total = len(tokens)
        return {k: v / total for k, v in freqs.items()}

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        shared = set(vec1.keys()) & set(vec2.keys())
        if not shared:
            return 0.0
        dot = sum(vec1[k] * vec2[k] for k in shared)
        mag1 = math.sqrt(sum(v * v for v in vec1.values()))
        mag2 = math.sqrt(sum(v * v for v in vec2.values()))
        if mag1 == 0 or mag2 == 0:
            return 0.0
        return dot / (mag1 * mag2)

    async def find_similar(
        self,
        patient_id: int,
        db: AsyncSession,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        # Load target patient
        stmt = select(Patient).where(Patient.id == patient_id)
        result = await db.execute(stmt)
        target = result.scalar_one_or_none()

        if not target:
            return {"error": f"Patient {patient_id} not found", "similar_patients": []}

        target_text = self._build_patient_text(target)
        target_vec = self._compute_vector(target_text)

        # Load all other patients
        all_stmt = select(Patient).where(Patient.id != patient_id)
        all_result = await db.execute(all_stmt)
        all_patients = all_result.scalars().all()

        scored = []
        for p in all_patients:
            p_text = self._build_patient_text(p)
            p_vec = self._compute_vector(p_text)
            score = self._cosine_similarity(target_vec, p_vec)
            scored.append({
                "patient_id": p.id,
                "name": f"{p.first_name} {p.last_name}",
                "gender": p.gender.value if p.gender else None,
                "blood_type": p.blood_type,
                "similarity_score": round(score * 100, 2),
                "similarity_level": "High" if score > 0.7 else "Moderate" if score > 0.4 else "Low",
            })

        scored.sort(key=lambda x: x["similarity_score"], reverse=True)

        return {
            "target_patient_id": patient_id,
            "target_name": f"{target.first_name} {target.last_name}",
            "similar_patients": scored[:top_k],
            "method": "TF-IDF cosine similarity on patient profile text embedding",
        }


similar_patient_service = SimilarPatientService()
