"""High-level chat orchestration logic."""
from typing import Dict

from .memory import ConversationMemory
from ..rag import ask_question as rag_ask_question


class ChatOrchestrator:
    """Bridge between chat endpoints and the RAG pipeline."""

    def __init__(self) -> None:
        self.memory = ConversationMemory()

    def handle_question(self, question: str, *, compare: bool = False) -> Dict[str, object]:
        if not question:
            return {"answer": "Please provide a question about the contract."}
        self.memory.add("user", question)
        response = rag_ask_question(question, compare=compare)
        answer = response.get("answer", "Unable to generate an answer at this time.")
        self.memory.add("assistant", answer)
        response.setdefault("answer", answer)
        return response

    async def close(self) -> None:
        self.memory.clear()
