"""
App-specific errors.

Services raise these (they know nothing about HTTP). main.py registers one
handler that turns any AppError into a JSON response with the right status
code, so endpoints don't need try/except blocks.
"""


class AppError(Exception):
    status_code: int = 400

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class FileValidationError(AppError):
    """The uploaded file is missing, too big, or not a PDF."""


class PDFProcessingError(AppError):
    """The PDF could not be read or has no extractable text."""

    status_code = 422


class NoDocumentsError(AppError):
    """A question was asked before any PDF was uploaded."""


class DocumentNotFoundError(AppError):
    status_code = 404


class MissingAPIKeyError(AppError):
    status_code = 503

    def __init__(self) -> None:
        super().__init__("OPENAI_API_KEY is not set. Add it to backend/.env and restart the server.")
