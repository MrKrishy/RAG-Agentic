"""Risk analysis utilities."""
from typing import List


class RiskAnalyzer:
    """Assign risk scores to detected clauses."""

    def score(self, clauses: List[dict]) -> List[dict]:
        for clause in clauses:
            clause.setdefault("risk_score", 50)
        return clauses
