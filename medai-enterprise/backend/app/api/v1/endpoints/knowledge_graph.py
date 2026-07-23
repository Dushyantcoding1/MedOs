from fastapi import APIRouter, Depends, Query
from app.api.deps import get_current_user
from app.models.user import User
from app.services.knowledge_graph_service import knowledge_graph_service

router = APIRouter()


@router.get("/disease/{disease_name}")
async def get_disease_knowledge_graph(
    disease_name: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get the full knowledge graph for a disease.
    Returns nodes (disease, symptoms, tests, treatments, medicines, complications)
    and directed edges representing clinical relationships.
    """
    return knowledge_graph_service.get_disease_graph(disease_name)


@router.get("/symptom/{symptom}")
async def get_symptom_treatment_path(
    symptom: str,
    current_user: User = Depends(get_current_user),
):
    """
    Given a symptom, find associated diseases and their treatment pathways.
    Useful for differential diagnosis support.
    """
    return knowledge_graph_service.get_treatment_path(symptom)


@router.get("/diseases")
async def list_available_diseases(
    current_user: User = Depends(get_current_user),
):
    """List all diseases available in the knowledge graph."""
    return {"diseases": knowledge_graph_service.list_diseases()}
