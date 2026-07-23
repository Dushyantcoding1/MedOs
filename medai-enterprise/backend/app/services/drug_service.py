import json
import os
from typing import List, Dict, Any, Optional

DRUG_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "artifacts", "drug_db.json")
_DRUG_DB: List[Dict[str, Any]] = []


def _load_db():
    global _DRUG_DB
    if not _DRUG_DB:
        path = os.path.abspath(DRUG_DB_PATH)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                _DRUG_DB = json.load(f)
        else:
            # Minimal fallback
            _DRUG_DB = []


class DrugService:
    """Drug Intelligence service for Module 16 — search, dosage, interactions."""

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        _load_db()
        q = query.lower().strip()
        results = []
        for drug in _DRUG_DB:
            if (
                q in drug.get("name", "").lower()
                or q in drug.get("generic_name", "").lower()
                or q in drug.get("drug_class", "").lower()
            ):
                results.append(self._safe_drug(drug))
        return results[:limit]

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        _load_db()
        for drug in _DRUG_DB:
            if drug.get("name", "").lower() == name.lower():
                return self._safe_drug(drug)
        return None

    def check_interactions(self, drug_names: List[str]) -> Dict[str, Any]:
        """Check for drug-drug interactions between the provided list of drugs."""
        _load_db()
        alerts = []
        drug_names_lower = [d.lower() for d in drug_names]

        for drug in _DRUG_DB:
            if drug.get("name", "").lower() not in drug_names_lower:
                continue
            interactions = drug.get("interactions", [])
            if not interactions:
                continue
            for interaction in interactions:
                interacting_drug = interaction.get("drug", "").lower()
                # Check if the interacting drug is also in our list
                for other_name in drug_names_lower:
                    if interacting_drug in other_name or other_name in interacting_drug:
                        alerts.append({
                            "drug_a": drug["name"],
                            "drug_b": interaction.get("drug"),
                            "severity": interaction.get("severity", "Unknown"),
                            "clinical_effect": interaction.get("effect", ""),
                            "recommendation": "Consult clinical pharmacist before co-administering."
                        })

        return {
            "drugs_checked": drug_names,
            "interactions_found": len(alerts),
            "interaction_alerts": alerts,
            "safe": len([a for a in alerts if a["severity"] == "High"]) == 0,
            "disclaimer": "Interaction checks are for clinical decision support only. Verify with clinical pharmacist."
        }

    def _safe_drug(self, drug: Dict) -> Dict:
        return {
            "name": drug.get("name"),
            "generic_name": drug.get("generic_name"),
            "drug_class": drug.get("drug_class"),
            "standard_dose": drug.get("standard_dose"),
            "max_dose": drug.get("max_dose"),
            "mechanism": drug.get("mechanism"),
            "indications": drug.get("indications", []),
            "contraindications": drug.get("contraindications", []),
            "side_effects": drug.get("side_effects", {}),
            "interactions": drug.get("interactions", []),
            "pregnancy_category": drug.get("pregnancy_category"),
            "half_life": drug.get("half_life"),
            "monitoring": drug.get("monitoring"),
            "dosage_forms": drug.get("dosage_forms", []),
        }


drug_service = DrugService()
