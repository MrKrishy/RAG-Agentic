"""Report generation utilities."""


class ReportBuilder:
    """Produce structured summaries and exported artifacts."""

    def build_summary(self, contract_id: int) -> dict:
        # TODO: integrate template-driven PDF generation
        return {
            "contract_id": contract_id,
            "summary": "Report generation not yet implemented",
        }
