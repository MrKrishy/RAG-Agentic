"""FastAPI application entrypoint."""
import asyncio
import logging

from fastapi import FastAPI

from .api import api_router
from .config import get_settings
from .rag import get_status, initialize_rag_system

logger = logging.getLogger(__name__)

settings = get_settings()
app = FastAPI(title=settings.app_name, debug=settings.debug)
app.include_router(api_router, prefix="/api")


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize the RAG system when the API boots up."""
    loop = asyncio.get_running_loop()
    success = await loop.run_in_executor(None, initialize_rag_system)
    status_text = get_status().get("status")
    if success:
        logger.info("RAG initialized: %s", status_text)
    else:
        logger.error("RAG initialization failed: %s", status_text)


@app.get("/health", response_model=dict)
def healthcheck() -> dict:
    """Basic healthcheck endpoint."""
    return {"status": "ok"}
