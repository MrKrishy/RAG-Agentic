"""Endpoints for recording reviewer decisions."""
from fastapi import APIRouter

router = APIRouter()


decisions_store: list[dict] = []


@router.post("/", response_model=dict, status_code=201)
def record_decision(decision: dict) -> dict:
    """Persist a reviewer decision (in-memory placeholder)."""
    decisions_store.append(decision)
    return {"message": "Decision recorded", "total": len(decisions_store)}


@router.get("/", response_model=list[dict])
def list_decisions() -> list[dict]:
    """Return recorded decisions from the placeholder store."""
    return decisions_store
