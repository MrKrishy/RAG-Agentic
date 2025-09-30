"""FastAPI router exports."""
from fastapi import APIRouter

from . import chat, contracts, decisions, reports

api_router = APIRouter()
api_router.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
api_router.include_router(decisions.router, prefix="/decisions", tags=["decisions"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])

__all__ = ["api_router"]
