"""Contract report generation endpoints."""
from fastapi import APIRouter

from ..services.reporter import ReportBuilder

router = APIRouter()

report_builder = ReportBuilder()


@router.get("/{contract_id}", response_model=dict)
def generate_report(contract_id: int) -> dict:
    """Return a lightweight summary until PDF generation is wired up."""
    return report_builder.build_summary(contract_id)
