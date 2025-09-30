"""Contract upload and retrieval endpoints."""
from typing import List

from fastapi import APIRouter, HTTPException

from ..models import Contract

router = APIRouter()


@router.get("/", response_model=List[dict])
def list_contracts() -> List[dict]:
    """Return a placeholder list of contracts."""
    # TODO: wire up real database logic
    return [
        {"id": 1, "title": "Sample Contract", "status": "analyzing"},
    ]


@router.post("/", response_model=dict, status_code=201)
def upload_contract() -> dict:
    """Accept contract uploads (placeholder)."""
    if not Contract.__tablename__:
        raise HTTPException(status_code=500, detail="Model not configured")
    return {"message": "Upload endpoint not yet implemented"}
