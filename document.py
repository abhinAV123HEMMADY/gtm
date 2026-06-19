"""Extract plain text from uploaded product/event source documents."""

from io import BytesIO
from pathlib import Path

import pypdf
from docx import Document


def extract_text(data: bytes, filename: str) -> str:
    suffix = Path(filename).suffix.lower()

    if suffix in (".md", ".txt"):
        return data.decode("utf-8")

    if suffix == ".pdf":
        reader = pypdf.PdfReader(BytesIO(data))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)

    if suffix == ".docx":
        doc = Document(BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)

    raise ValueError(f"Unsupported file type: {suffix}")
