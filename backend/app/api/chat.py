"""Conversational agent endpoints backed by the RAG pipeline."""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from ..agent.orchestrator import ChatOrchestrator
from ..rag import get_status, initialize_rag_system

router = APIRouter()
orchestrator = ChatOrchestrator()


@router.get("/status", response_model=dict)
def rag_status() -> dict:
    """Expose current RAG readiness and available documents."""
    return get_status()


@router.post("/initialize", response_model=dict)
def initialize() -> dict:
    """Force re-indexing of local PDFs and refresh embeddings."""
    success = initialize_rag_system(force=True)
    status = get_status()
    if not success:
        raise HTTPException(status_code=500, detail=status.get("status", "Initialization failed"))
    return status


@router.post("/ask", response_model=dict)
def ask_question(payload: dict) -> dict:
    """Handle chat questions and optional comparison requests."""
    question = payload.get("question", "")
    compare = bool(payload.get("compare", False))
    response = orchestrator.handle_question(question, compare=compare)
    if "error" in response:
        raise HTTPException(status_code=503, detail=response["error"])
    response["question"] = question
    return response


@router.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Provide a simple WebSocket chat loop backed by the RAG engine."""
    await websocket.accept()
    try:
        while True:
            question = await websocket.receive_text()
            response = orchestrator.handle_question(question)
            payload = response.get("answer", response.get("error", "Unable to respond."))
            await websocket.send_text(payload)
    except WebSocketDisconnect:
        await orchestrator.close()
