"""
Knowledge Graph Service for Module 20.
Provides disease → symptom → test → treatment → medicine graph traversal.
Uses seeded kg_data.json as the graph store.
"""
import json
import os
from typing import Dict, Any, List, Optional

KG_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "artifacts", "kg_data.json")

# Hardcoded medical knowledge graph for immediate use
MEDICAL_KG = {
    "Pneumonia": {
        "type": "disease",
        "icd_code": "J18.9",
        "symptoms": ["Fever", "Cough with sputum", "Dyspnea", "Pleuritic chest pain", "Fatigue", "Tachypnea", "Crackles on auscultation"],
        "diagnostic_tests": ["Chest X-Ray (PA + Lateral)", "CBC with differential", "CRP/ESR", "Blood cultures x2", "Sputum Gram stain + culture", "Procalcitonin", "ABG if SpO2 < 94%"],
        "treatments": ["Ceftriaxone 1g IV daily + Azithromycin 500mg OD (CAP)", "Piperacillin-tazobactam (HAP/VAP)", "Oxygen supplementation to maintain SpO2 > 94%", "IV fluids if dehydrated", "Analgesics/antipyretics"],
        "medicines": ["Ceftriaxone", "Azithromycin", "Amoxicillin-Clavulanate", "Oxygen"],
        "complications": ["Sepsis", "Pleural effusion", "Lung abscess", "ARDS", "Respiratory failure"],
        "body_parts": ["Lungs", "Respiratory tract"],
        "risk_factors": ["Age > 65", "Immunocompromised", "COPD", "Smoking", "Aspiration"],
    },
    "Type 2 Diabetes Mellitus": {
        "type": "disease",
        "icd_code": "E11.9",
        "symptoms": ["Polyuria", "Polydipsia", "Polyphagia", "Unexplained weight loss", "Fatigue", "Blurred vision", "Frequent infections", "Slow healing wounds"],
        "diagnostic_tests": ["Fasting Plasma Glucose (FPG >= 126 mg/dL)", "HbA1c (>= 6.5%)", "2-hour OGTT (>= 200 mg/dL)", "Random plasma glucose (>= 200 mg/dL + symptoms)"],
        "treatments": ["Lifestyle modification (diet + 150 min/week exercise)", "Metformin first-line", "GLP-1 agonists (cardiovascular benefit)", "SGLT-2 inhibitors (renal protection)", "Insulin (when oral agents insufficient)"],
        "medicines": ["Metformin", "Semaglutide (Ozempic)", "Empagliflozin (Jardiance)", "Insulin Glargine", "Sitagliptin"],
        "complications": ["Diabetic nephropathy", "Retinopathy", "Peripheral neuropathy", "Cardiovascular disease", "Diabetic foot", "DKA"],
        "body_parts": ["Pancreas", "Blood vessels", "Kidneys", "Eyes", "Nerves"],
        "risk_factors": ["Obesity (BMI > 30)", "Family history", "Age > 45", "Gestational diabetes", "Sedentary lifestyle"],
    },
    "Hypertension": {
        "type": "disease",
        "icd_code": "I10",
        "symptoms": ["Usually asymptomatic ('silent killer')", "Headache (severe)", "Visual disturbances", "Chest pain (hypertensive crisis)", "Epistaxis"],
        "diagnostic_tests": ["Blood pressure (>= 130/80 Stage 1; >= 140/90 Stage 2)", "Ambulatory BP monitoring (ABPM)", "ECG (LVH)", "Echocardiogram", "Renal function (creatinine, eGFR)", "Urinalysis", "Lipid panel"],
        "treatments": ["Lifestyle: DASH diet, sodium restriction (< 2.3g/day), weight loss, exercise", "ACE inhibitors / ARBs (first-line in diabetes/CKD)", "Calcium channel blockers", "Thiazide diuretics", "Beta-blockers (heart failure)"],
        "medicines": ["Lisinopril", "Amlodipine", "Hydrochlorothiazide", "Losartan", "Carvedilol"],
        "complications": ["Stroke", "MI", "Heart failure", "CKD", "Hypertensive retinopathy", "Aortic dissection"],
        "body_parts": ["Heart", "Blood vessels", "Brain", "Kidneys", "Eyes"],
        "risk_factors": ["Obesity", "Sodium-rich diet", "Sedentary lifestyle", "Family history", "Age", "Alcohol", "Smoking"],
    },
    "Atrial Fibrillation": {
        "type": "disease",
        "icd_code": "I48.0",
        "symptoms": ["Palpitations", "Fatigue", "Dyspnea", "Chest discomfort", "Dizziness", "Exercise intolerance"],
        "diagnostic_tests": ["12-lead ECG (irregular rhythm, absent P-waves, variable RR intervals)", "Holter monitor (24-48h)", "Echocardiogram", "TSH (thyroid)", "CBC", "BMP", "CXR"],
        "treatments": ["Rate control: beta-blockers, calcium channel blockers, digoxin", "Rhythm control: amiodarone, flecainide, cardioversion", "Anticoagulation: Warfarin (INR 2-3) or DOACs (apixaban, rivaroxaban)", "Catheter ablation (paroxysmal AF)"],
        "medicines": ["Metoprolol", "Digoxin", "Amiodarone", "Apixaban (Eliquis)", "Warfarin", "Diltiazem"],
        "complications": ["Stroke (4-5x increased risk)", "Heart failure", "Systemic embolism", "Cardiomyopathy"],
        "body_parts": ["Heart (atria)", "Brain", "Systemic vasculature"],
        "risk_factors": ["Age > 65", "Hypertension", "Heart disease", "Obesity", "Alcohol", "Thyroid disease", "Sleep apnea"],
    },
    "Community-Acquired Pneumonia (CAP)": {
        "type": "disease",
        "icd_code": "J15.9",
        "symptoms": ["Productive cough", "Fever (>38.5°C)", "Pleuritic chest pain", "Dyspnea", "Rigors", "Reduced breath sounds"],
        "diagnostic_tests": ["Chest X-Ray (lobar consolidation)", "Sputum culture", "Blood cultures", "CBC", "CRP", "Pneumococcal + Legionella urinary antigens", "Procalcitonin", "Pulse oximetry"],
        "treatments": ["Mild (outpatient): Amoxicillin or Doxycycline", "Moderate (inpatient): Ceftriaxone + Azithromycin", "Severe (ICU): Pip-tazo + Azithromycin or respiratory fluoroquinolone"],
        "medicines": ["Ceftriaxone", "Azithromycin", "Amoxicillin", "Levofloxacin", "Piperacillin-tazobactam"],
        "complications": ["Septic shock", "Respiratory failure", "Empyema", "Lung abscess"],
        "body_parts": ["Lungs", "Pleura"],
        "risk_factors": ["Elderly", "Immunocompromised", "Alcohol", "Aspiration", "COPD"],
    },
}


class KnowledgeGraphService:
    """Module 20 — Knowledge Graph for disease → symptoms → tests → treatments → medicines."""

    def get_disease_graph(self, disease_name: str) -> Dict[str, Any]:
        """Return full knowledge graph for a disease."""
        # Direct match
        for key, data in MEDICAL_KG.items():
            if disease_name.lower() in key.lower() or key.lower() in disease_name.lower():
                return {
                    "disease": key,
                    "icd_code": data.get("icd_code"),
                    "nodes": self._build_nodes(key, data),
                    "edges": self._build_edges(key, data),
                    "summary": {
                        "symptoms_count": len(data.get("symptoms", [])),
                        "tests_count": len(data.get("diagnostic_tests", [])),
                        "treatments_count": len(data.get("treatments", [])),
                        "medicines_count": len(data.get("medicines", [])),
                        "complications_count": len(data.get("complications", [])),
                    },
                    "data": data,
                }

        return {
            "disease": disease_name,
            "error": f"Disease '{disease_name}' not found in knowledge graph.",
            "available_diseases": list(MEDICAL_KG.keys()),
            "nodes": [],
            "edges": [],
        }

    def get_treatment_path(self, symptom: str) -> Dict[str, Any]:
        """Given a symptom, find diseases and their treatments."""
        matches = []
        sym_lower = symptom.lower()

        for disease_name, data in MEDICAL_KG.items():
            symptoms = [s.lower() for s in data.get("symptoms", [])]
            if any(sym_lower in s for s in symptoms):
                matches.append({
                    "disease": disease_name,
                    "icd_code": data.get("icd_code"),
                    "matching_symptom": symptom,
                    "treatments": data.get("treatments", []),
                    "medicines": data.get("medicines", []),
                    "next_tests": data.get("diagnostic_tests", [])[:3],
                })

        return {
            "query_symptom": symptom,
            "diseases_found": len(matches),
            "treatment_paths": matches,
            "disclaimer": "These are clinical reference pathways. Always correlate with full clinical presentation.",
        }

    def list_diseases(self) -> List[str]:
        return list(MEDICAL_KG.keys())

    def _build_nodes(self, disease: str, data: Dict) -> List[Dict]:
        nodes = [{"id": f"d_{disease}", "label": disease, "type": "disease", "icd": data.get("icd_code")}]
        for s in data.get("symptoms", []):
            nodes.append({"id": f"s_{s}", "label": s, "type": "symptom"})
        for t in data.get("diagnostic_tests", []):
            nodes.append({"id": f"t_{t[:30]}", "label": t[:50], "type": "test"})
        for tr in data.get("treatments", []):
            nodes.append({"id": f"tr_{tr[:30]}", "label": tr[:50], "type": "treatment"})
        for m in data.get("medicines", []):
            nodes.append({"id": f"m_{m}", "label": m, "type": "medicine"})
        for c in data.get("complications", []):
            nodes.append({"id": f"c_{c}", "label": c, "type": "complication"})
        return nodes

    def _build_edges(self, disease: str, data: Dict) -> List[Dict]:
        edges = []
        d_id = f"d_{disease}"
        for s in data.get("symptoms", []):
            edges.append({"source": d_id, "target": f"s_{s}", "relation": "has_symptom"})
        for t in data.get("diagnostic_tests", []):
            edges.append({"source": d_id, "target": f"t_{t[:30]}", "relation": "diagnosed_by"})
        for tr in data.get("treatments", []):
            edges.append({"source": d_id, "target": f"tr_{tr[:30]}", "relation": "treated_with"})
        for m in data.get("medicines", []):
            edges.append({"source": d_id, "target": f"m_{m}", "relation": "prescribed_drug"})
        for c in data.get("complications", []):
            edges.append({"source": d_id, "target": f"c_{c}", "relation": "causes_complication"})
        return edges


knowledge_graph_service = KnowledgeGraphService()
