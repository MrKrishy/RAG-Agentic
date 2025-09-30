"""Vector retrieval helpers."""
from typing import List


class RetrievalService:
    """Fetch relevant context snippets."""

    def search(self, query: str) -> List[str]:
        if not query:
            return []
        return [f"Context snippet for: {query}"]
