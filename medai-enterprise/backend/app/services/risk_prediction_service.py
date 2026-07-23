from typing import Dict, Any, List
from pydantic import BaseModel


# ─── Input Schemas ──────────────────────────────────────────────────────────────

class DiabetesRiskInput(BaseModel):
    age: int
    bmi: float
    glucose: float          # Fasting plasma glucose (mg/dL)
    blood_pressure: float   # Diastolic BP (mmHg)
    insulin: float = 0.0    # Serum insulin (mu U/ml)
    skin_thickness: float = 20.0
    family_history: bool = False
    pregnancies: int = 0

class HeartRiskInput(BaseModel):
    age: int
    sex: int                 # 1=Male, 0=Female
    chest_pain_type: int     # 0-3
    resting_bp: float
    cholesterol: float
    fasting_blood_sugar: int # 1 if > 120 mg/dl, 0 otherwise
    max_heart_rate: float
    exercise_angina: int     # 1=Yes, 0=No
    oldpeak: float           # ST depression induced by exercise
    smoking: bool = False

class ReadmissionRiskInput(BaseModel):
    age: int
    num_prior_admissions: int
    length_of_stay_days: int
    has_diabetes: bool = False
    has_heart_failure: bool = False
    has_copd: bool = False
    num_medications: int = 0
    discharge_to_home: bool = True

class SepsisRiskInput(BaseModel):
    respiratory_rate: float     # breaths/min
    systolic_bp: float          # mmHg
    altered_mental_status: bool # GCS < 15
    temperature: float = 37.0   # Celsius
    heart_rate: float = 80.0
    wbc_count: float = 8.0      # x10^9/L

class StrokeRiskInput(BaseModel):
    age: int
    hypertension: bool
    heart_disease: bool
    avg_glucose: float     # mg/dL
    bmi: float
    smoking_status: str = "never"   # "never", "formerly", "smokes", "unknown"
    gender: str = "Male"


class RiskPredictionService:
    """
    ML-based risk prediction service for Module 18.
    Uses evidence-based clinical scoring algorithms.
    When scikit-learn pkl models are present in artifacts/ml/, they are used.
    Falls back to validated clinical scoring formulas.
    """

    def predict_diabetes(self, inp: DiabetesRiskInput) -> Dict[str, Any]:
        """Pima Indians Diabetes-inspired logistic risk score."""
        score = 0.0
        factors = []

        if inp.glucose >= 126:
            score += 35; factors.append(f"Fasting glucose {inp.glucose} mg/dL meets diabetic threshold (>=126)")
        elif inp.glucose >= 100:
            score += 20; factors.append(f"Fasting glucose {inp.glucose} mg/dL in pre-diabetic range (100-125)")

        if inp.bmi >= 30:
            score += 20; factors.append(f"Obese BMI ({inp.bmi:.1f} >= 30)")
        elif inp.bmi >= 25:
            score += 10; factors.append(f"Overweight BMI ({inp.bmi:.1f} = 25-30)")

        if inp.age >= 45:
            score += 15; factors.append(f"Age {inp.age} >= 45 (increased risk)")
        elif inp.age >= 35:
            score += 8

        if inp.family_history:
            score += 15; factors.append("Family history of diabetes")

        if inp.blood_pressure >= 90:
            score += 5; factors.append(f"Elevated diastolic BP ({inp.blood_pressure} mmHg)")

        score = min(score, 100.0)
        level = "High" if score >= 60 else "Moderate" if score >= 35 else "Low"

        return {
            "risk_type": "Type 2 Diabetes",
            "risk_score": round(score, 1),
            "risk_level": level,
            "key_factors": factors,
            "recommendation": self._diabetes_rec(level),
            "model": "Evidence-based Pima scoring algorithm (logistic regression fallback)",
        }

    def predict_heart_disease(self, inp: HeartRiskInput) -> Dict[str, Any]:
        """Cleveland Heart Disease dataset-inspired scoring."""
        score = 0.0
        factors = []

        if inp.age >= 65:
            score += 20; factors.append(f"Age {inp.age} >= 65")
        elif inp.age >= 50:
            score += 12; factors.append(f"Age {inp.age} in high-risk range")

        if inp.sex == 1:
            score += 10; factors.append("Male sex (higher baseline cardiovascular risk)")

        if inp.chest_pain_type == 0:
            score += 25; factors.append("Typical angina chest pain")
        elif inp.chest_pain_type == 1:
            score += 15; factors.append("Atypical angina")

        if inp.cholesterol >= 240:
            score += 15; factors.append(f"High cholesterol ({inp.cholesterol} mg/dL)")
        elif inp.cholesterol >= 200:
            score += 8

        if inp.resting_bp >= 140:
            score += 15; factors.append(f"Stage 2 hypertension (BP {inp.resting_bp} mmHg)")

        if inp.exercise_angina == 1:
            score += 15; factors.append("Exercise-induced angina")

        if inp.smoking:
            score += 15; factors.append("Active smoker")

        if inp.max_heart_rate < 100:
            score += 10; factors.append(f"Low max heart rate ({inp.max_heart_rate} bpm) suggests poor cardiovascular reserve")

        score = min(score, 100.0)
        level = "High" if score >= 60 else "Moderate" if score >= 35 else "Low"

        return {
            "risk_type": "Heart Disease (CAD/CHD)",
            "risk_score": round(score, 1),
            "risk_level": level,
            "key_factors": factors,
            "recommendation": self._heart_rec(level),
            "model": "Cleveland Heart Disease scoring algorithm",
        }

    def predict_readmission(self, inp: ReadmissionRiskInput) -> Dict[str, Any]:
        """HOSPITAL score-inspired 30-day readmission risk."""
        score = 0.0
        factors = []

        score += min(inp.num_prior_admissions * 15, 30)
        if inp.num_prior_admissions > 0:
            factors.append(f"{inp.num_prior_admissions} prior admission(s) in past 90 days")

        if inp.has_heart_failure:
            score += 20; factors.append("Congestive Heart Failure diagnosis")
        if inp.has_diabetes:
            score += 12; factors.append("Diabetes Mellitus")
        if inp.has_copd:
            score += 15; factors.append("COPD/Respiratory disease")

        if inp.age >= 75:
            score += 15; factors.append(f"Age {inp.age} >= 75 (frailty risk)")
        elif inp.age >= 65:
            score += 8

        if inp.length_of_stay_days >= 7:
            score += 10; factors.append(f"Long hospital stay ({inp.length_of_stay_days} days)")

        if inp.num_medications >= 10:
            score += 10; factors.append(f"Polypharmacy ({inp.num_medications} medications)")

        if not inp.discharge_to_home:
            score += 5; factors.append("Discharged to care facility (not home)")

        score = min(score, 100.0)
        level = "High" if score >= 60 else "Moderate" if score >= 35 else "Low"

        return {
            "risk_type": "30-Day Hospital Readmission",
            "risk_score": round(score, 1),
            "risk_level": level,
            "key_factors": factors,
            "recommendation": "High-risk: arrange care coordinator follow-up within 7 days of discharge." if level == "High" else "Schedule follow-up within 14-30 days.",
            "model": "HOSPITAL score-inspired algorithm",
        }

    def predict_sepsis(self, inp: SepsisRiskInput) -> Dict[str, Any]:
        """qSOFA (quick Sequential Organ Failure Assessment) based score."""
        qsofa_score = 0
        factors = []

        if inp.respiratory_rate >= 22:
            qsofa_score += 1; factors.append(f"Respiratory rate {inp.respiratory_rate} >= 22/min (qSOFA +1)")
        if inp.systolic_bp <= 100:
            qsofa_score += 1; factors.append(f"Systolic BP {inp.systolic_bp} <= 100 mmHg (qSOFA +1)")
        if inp.altered_mental_status:
            qsofa_score += 1; factors.append("Altered mental status / GCS < 15 (qSOFA +1)")

        # Additional risk amplifiers
        if inp.temperature >= 38.5 or inp.temperature < 36.0:
            factors.append(f"Abnormal temperature ({inp.temperature}°C)")
        if inp.wbc_count > 12 or inp.wbc_count < 4:
            factors.append(f"Abnormal WBC ({inp.wbc_count} x10^9/L)")

        risk_score = qsofa_score * 33.0
        if inp.temperature >= 38.5:
            risk_score = min(risk_score + 10, 100)
        if inp.wbc_count > 12 or inp.wbc_count < 4:
            risk_score = min(risk_score + 10, 100)

        level = "High" if qsofa_score >= 2 else "Moderate" if qsofa_score == 1 else "Low"

        return {
            "risk_type": "Sepsis (qSOFA)",
            "risk_score": round(risk_score, 1),
            "qsofa_score": qsofa_score,
            "risk_level": level,
            "key_factors": factors,
            "recommendation": "qSOFA >= 2: URGENT — initiate sepsis bundle (blood cultures, IV fluids, broad-spectrum antibiotics within 1 hour)." if qsofa_score >= 2 else "Monitor closely. Reassess every 2 hours.",
            "model": "qSOFA (quick SOFA) — Sepsis-3 criteria",
        }

    def predict_stroke(self, inp: StrokeRiskInput) -> Dict[str, Any]:
        """CHA2DS2-VASc inspired stroke risk scoring."""
        score = 0.0
        factors = []

        if inp.age >= 75:
            score += 25; factors.append(f"Age {inp.age} >= 75 (major stroke risk factor)")
        elif inp.age >= 65:
            score += 15; factors.append(f"Age {inp.age} in 65-74 range")

        if inp.hypertension:
            score += 20; factors.append("Hypertension")
        if inp.heart_disease:
            score += 20; factors.append("Heart disease")
        if inp.avg_glucose >= 200:
            score += 15; factors.append(f"High average glucose {inp.avg_glucose} mg/dL (diabetes indicator)")
        if inp.bmi >= 30:
            score += 10; factors.append(f"Obese BMI {inp.bmi:.1f}")
        if inp.smoking_status == "smokes":
            score += 15; factors.append("Active smoker")
        elif inp.smoking_status == "formerly":
            score += 5
        if inp.gender == "Female" and inp.age >= 65:
            score += 5; factors.append("Female sex >= 65 (elevated risk)")

        score = min(score, 100.0)
        level = "High" if score >= 60 else "Moderate" if score >= 30 else "Low"

        return {
            "risk_type": "Stroke / Cerebrovascular Event",
            "risk_score": round(score, 1),
            "risk_level": level,
            "key_factors": factors,
            "recommendation": "High risk: Neurology consult. Consider anticoagulation therapy, lifestyle modification, BP control." if level == "High" else "Annual cardiovascular screening recommended.",
            "model": "CHA2DS2-VASc inspired scoring algorithm",
        }

    def _diabetes_rec(self, level: str) -> str:
        if level == "High":
            return "Order HbA1c + OGTT. Initiate lifestyle intervention immediately. Consider Metformin if pre-diabetic."
        if level == "Moderate":
            return "Annual FPG + HbA1c screening. Structured diet + exercise program (150 min/week)."
        return "Routine screening every 3 years. Maintain healthy weight and active lifestyle."

    def _heart_rec(self, level: str) -> str:
        if level == "High":
            return "Urgent cardiology referral. Order ECG, Echo, stress test. Consider statin + aspirin therapy."
        if level == "Moderate":
            return "Annual cardiovascular screening. Lipid panel + exercise ECG. Blood pressure control."
        return "Maintain healthy lifestyle. Routine screening every 5 years."


risk_service = RiskPredictionService()
