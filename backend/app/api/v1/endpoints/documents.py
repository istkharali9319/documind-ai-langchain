"""List and delete uploaded documents."""
from fastapi import APIRouter, status
from fastapi.concurrency import run_in_threadpool

from app.repositories.document_repository import document_repository
from app.schemas.document import DocumentListResponse
from app.services.pdf_service import clear_all_documents, delete_document
from app.utils.response_formatter import format_document

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=DocumentListResponse)
def list_documents() -> DocumentListResponse:
    return DocumentListResponse(documents=[format_document(r) for r in document_repository.list_all()])


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_document(document_id: str) -> None:
    await run_in_threadpool(delete_document, document_id)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def remove_all_documents() -> None:
    await run_in_threadpool(clear_all_documents)
