"""Simple contract ingestion pipeline for local PDFs."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .services.analyzer import RiskAnalyzer
from .services.detector import ClauseDetector
from .services.extractor import DocumentExtractor


def iter_contract_files(root: Path) -> Iterable[Path]:
    """Yield PDF files from the storage directory."""
    for path in sorted(root.glob("*.pdf")):
        if path.is_file():
            yield path


def ingest_contracts(input_dir: Path, output_dir: Path) -> list[dict]:
    """Extract text, detect clauses, and write simple JSON summaries."""
    extractor = DocumentExtractor()
    detector = ClauseDetector()
    analyzer = RiskAnalyzer()

    output_dir.mkdir(parents=True, exist_ok=True)

    ingested: list[dict] = []
    for contract_path in iter_contract_files(input_dir):
        raw_text = extractor.extract_text(contract_path)
        clauses = detector.detect(raw_text)
        analyzed = analyzer.score(clauses)
        summary = {
            "file_name": contract_path.name,
            "clause_count": len(analyzed),
            "clauses": analyzed,
        }
        target_file = output_dir / f"{contract_path.stem}.json"
        target_file.write_text(
            json.dumps(summary, indent=2),
            encoding="utf-8",
        )
        ingested.append(summary)
    return ingested


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    contracts_dir = base_dir / "storage" / "contracts"
    processed_dir = base_dir / "storage" / "processed"

    results = ingest_contracts(contracts_dir, processed_dir)
    print(f"Processed {len(results)} contract(s).")
