"""Agent tool abstractions."""
from dataclasses import dataclass
from typing import Protocol


class Tool(Protocol):
    """Basic callable protocol for agent tools."""

    name: str

    def run(self, query: str) -> str:  # pragma: no cover - interface definition
        ...


@dataclass
class KnowledgeBaseTool:
    """Lookup answers from a knowledge base (placeholder)."""

    name: str = "knowledge_base"

    def run(self, query: str) -> str:
        return f"Knowledge base does not yet contain data for: {query}"
