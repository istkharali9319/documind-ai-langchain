"""Checks an uploaded file before we spend time (and OpenAI money) on it."""
from pathlib import Path

from app.core.exceptions import FileValidationError

PDF_MAGIC_BYTES = b"%PDF-"  # every real PDF starts with these bytes


def safe_filename(name: str | None) -> str:
    """Drop any folder part a client might send, e.g. '../../etc/passwd'."""
    return Path(name or "document.pdf").name


def validate_pdf_upload(filename: str, data: bytes, max_bytes: int) -> None:
    if not filename.lower().endswith(".pdf"):
        raise FileValidationError("Only PDF files are allowed.")
    if not data:
        raise FileValidationError("The uploaded file is empty.")
    if len(data) > max_bytes:
        raise FileValidationError(f"File is larger than {max_bytes // (1024 * 1024)} MB.", status_code=413)
    # Don't trust the extension: check the file's actual content.
    if not data.startswith(PDF_MAGIC_BYTES):
        raise FileValidationError("This file is not a valid PDF.")
