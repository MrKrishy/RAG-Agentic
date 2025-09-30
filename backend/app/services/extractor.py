"""Document ingestion utilities."""
from pathlib import Path

from pypdf import PdfReader


class DocumentExtractor:
    """Extract text from PDF documents using pypdf."""

    def extract_text(self, file_path: Path) -> str:
        if not file_path.exists():
            raise FileNotFoundError(file_path)
        reader = PdfReader(str(file_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
