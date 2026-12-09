
import io
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def split_text(text: str, chunk_size: int = 1000, overlap: int = 150):
    text = text.strip()
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(0, end - overlap)

    return chunks


def process_uploaded_file(filename: str, file_bytes: bytes):
    suffix = Path(filename).suffix.lower()

    chunks = []
    all_text = []

    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(file_bytes))

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""

            if not page_text.strip():
                continue

            all_text.append(page_text)

            page_chunks = split_text(page_text)

            for chunk in page_chunks:
                chunks.append(
                    f"[Page: {page_number}]\n{chunk}"
                )

        text = "\n".join(all_text)

    elif suffix == ".txt":
        text = file_bytes.decode("utf-8", errors="replace")
        chunks = [
            f"[Page: unavailable]\n{chunk}"
            for chunk in split_text(text)
        ]

    elif suffix == ".docx":
        doc = Document(io.BytesIO(file_bytes))

        parts = [p.text for p in doc.paragraphs]

        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))

        text = "\n".join(parts)

        chunks = [
            f"[Page: unavailable]\n{chunk}"
            for chunk in split_text(text)
        ]

    else:
        raise ValueError(
            "Unsupported file type. Use PDF, DOCX, or TXT."
        )

    return text, chunks
