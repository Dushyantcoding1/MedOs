from sqlalchemy import Column, String, Text, JSON, Float
from app.database.base import Base


class Drug(Base):
    """Drug intelligence database model for Module 16."""
    __tablename__ = "drugs"

    name = Column(String(255), nullable=False, index=True, unique=True)
    generic_name = Column(String(255), nullable=True)
    drug_class = Column(String(100), nullable=True)     # e.g. Antibiotic, NSAID, ACE Inhibitor
    dosage_forms = Column(JSON, nullable=True)           # ["tablet", "capsule", "injection"]
    standard_dose = Column(String(255), nullable=True)
    max_dose = Column(String(100), nullable=True)
    mechanism = Column(Text, nullable=True)
    indications = Column(JSON, nullable=True)            # List of diseases/conditions
    contraindications = Column(JSON, nullable=True)      # List of contraindicated conditions
    side_effects = Column(JSON, nullable=True)           # {"common": [...], "serious": [...]}
    interactions = Column(JSON, nullable=True)           # [{"drug": "Warfarin", "severity": "High", "effect": "..."}]
    pregnancy_category = Column(String(10), nullable=True)  # A, B, C, D, X
    controlled_substance = Column(String(10), nullable=True)
    half_life = Column(String(50), nullable=True)
    monitoring = Column(Text, nullable=True)  # What to monitor (INR, renal function, etc.)
