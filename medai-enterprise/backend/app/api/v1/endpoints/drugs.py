from fastapi import APIRouter, Depends, Query
from typing import List
from app.api.deps import get_current_user
from app.models.user import User
from app.services.drug_service import drug_service
from pydantic import BaseModel

router = APIRouter()


class DrugInteractionRequest(BaseModel):
    drugs: List[str]


@router.get("/search")
async def search_drugs(
    q: str = Query(..., min_length=1, description="Drug name or drug class to search"),
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
):
    """Search drug database by name, generic name, or drug class."""
    results = drug_service.search(q, limit=limit)
    return {
        "query": q,
        "results_count": len(results),
        "drugs": results,
    }


@router.get("/{drug_name}")
async def get_drug_details(
    drug_name: str,
    current_user: User = Depends(get_current_user),
):
    """Get comprehensive drug profile: dosage, mechanism, indications, side effects, interactions."""
    drug = drug_service.get_by_name(drug_name)
    if not drug:
        return {
            "error": f"Drug '{drug_name}' not found in database.",
            "suggestion": "Try searching by partial name using /drugs/search?q=",
        }
    return drug


@router.post("/interactions")
async def check_drug_interactions(
    req: DrugInteractionRequest,
    current_user: User = Depends(get_current_user),
):
    """Check for drug-drug interactions between a list of medications."""
    if len(req.drugs) < 2:
        return {"error": "Please provide at least 2 drugs to check for interactions.", "interactions_found": 0}
    return drug_service.check_interactions(req.drugs)
