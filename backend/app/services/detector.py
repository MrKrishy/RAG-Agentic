"""Clause detection routines."""
from typing import List


class ClauseDetector:
    """Detect clauses and return basic metadata."""

    def detect(self, text: str) -> List[dict]:
        # TODO: replace with ML-powered detection
        if not text:
            return []
        return [
            {"title": "Termination", "risk_level": "medium", "content": text[:200]},
        ]
