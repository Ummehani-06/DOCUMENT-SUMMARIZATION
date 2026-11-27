from io import BytesIO
from pathlib import PurePath

import pymupdf
from docx import Document

MAX_DOCUMENT_CHARACTERS = 50_000
MAX_DOCUMENT_CHARACTER_TEXT = "50,000"


def clean_text(text: str) -> str:
    lines = []
    in_blank_line = False

    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if line:
            lines.append(line)
            in_blank_line = False
        elif lines and not in_blank_line:
            lines.append("")
            in_blank_line = True

    return "\n".join(lines).strip()


def load_document(file_bytes: bytes, file_name: str) -> str:
    extension = PurePath(file_name).suffix.lower()

    if extension == ".pdf":
        text = _load_pdf(file_bytes)
    elif extension == ".docx":
        text = _load_docx(file_bytes)
    elif extension == ".txt":
        try:
            text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text = file_bytes.decode("utf-8", errors="replace")
    else:
        raise ValueError("Unsupported file format. Upload PDF, DOCX, or TXT.")

    text = clean_text(text)
    if not text:
        raise ValueError("No readable text was found in the document.")

    return text[:MAX_DOCUMENT_CHARACTERS]


def _load_pdf(file_bytes: bytes) -> str:
    pages = []
    with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
        for page in document:
            pages.append(page.get_text("text"))
    return "\n".join(pages)


def _load_docx(file_bytes: bytes) -> str:
    document = Document(BytesIO(file_bytes))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    return "\n".join(paragraphs)
