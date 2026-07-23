from sqlalchemy import Column, String, ForeignKey, Enum, Integer
from sqlalchemy.orm import relationship
from app.database.base import Base
import enum


class KGNodeType(str, enum.Enum):
    disease = "disease"
    symptom = "symptom"
    test = "test"
    treatment = "treatment"
    medicine = "medicine"
    complication = "complication"
    body_part = "body_part"


class KGRelationType(str, enum.Enum):
    has_symptom = "has_symptom"
    diagnosed_by = "diagnosed_by"
    treated_with = "treated_with"
    prescribed_drug = "prescribed_drug"
    causes_complication = "causes_complication"
    affects = "affects"
    contraindicates = "contraindicates"


class KGNode(Base):
    """Knowledge Graph Node — represents disease, symptom, test, treatment, medicine."""
    __tablename__ = "kg_nodes"

    name = Column(String(255), nullable=False, index=True)
    node_type = Column(Enum(KGNodeType), nullable=False)
    description = Column(String(512), nullable=True)
    icd_code = Column(String(20), nullable=True)   # ICD-10 code for diseases

    # Edges where this node is source
    outgoing_edges = relationship("KGEdge", foreign_keys="KGEdge.source_id", back_populates="source")
    # Edges where this node is target
    incoming_edges = relationship("KGEdge", foreign_keys="KGEdge.target_id", back_populates="target")


class KGEdge(Base):
    """Knowledge Graph Edge — directed relationship between two nodes."""
    __tablename__ = "kg_edges"

    source_id = Column(ForeignKey("kg_nodes.id"), nullable=False, index=True)
    target_id = Column(ForeignKey("kg_nodes.id"), nullable=False, index=True)
    relation_type = Column(Enum(KGRelationType), nullable=False)
    confidence = Column(Integer, default=100)  # 0-100 confidence score

    source = relationship("KGNode", foreign_keys=[source_id], back_populates="outgoing_edges")
    target = relationship("KGNode", foreign_keys=[target_id], back_populates="incoming_edges")
