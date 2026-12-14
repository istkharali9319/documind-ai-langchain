"""
The upload pipeline for one PDF, plus deleting documents:

    validate -> save to storage/uploads -> load pages -> split into chunks
             -> embed + store in FAISS -> save a DocumentRecord
"""
import logging

from app.core.config import settings
from app.core.exceptions import DocumentNotFoundError, PDFProcessingError
from app.langchain.loaders import load_pdf
from app.langchain.text_splitter import split_documents
from app.repositories.document_repository import DocumentRecord, document_repository
from app.services import embedding_service
from app.services.vector_service import vector_service
from app.utils.file_validator import safe_filename, validate_pdf_upload

logger = logging.getLogger(__name__)


def ingest_pdf(data: bytes, original_filename: str | None) -> DocumentRecord:
    filename = safe_filename(original_filename)
    validate_pdf_upload(filename, data, settings.max_upload_bytes)
    embedding_service.get_embedding_model()  # fail fast if the API key is missing, before doing any work

    record = DocumentRecord(filename=filename, stored_path="", pages=0, chunks=0, chunk_ids=[])
    path = settings.uploads_dir / f"{record.id}.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

    try:
        # 1. Document Loader: PDF -> one Document per page
        try:
            pages = load_pdf(path)
        except Exception as exc:  # pypdf raises many different error types
            logger.warning("Could not parse %s: %s", filename, exc)
            raise PDFProcessingError("Could not read this PDF. Is it corrupted or password-protected?") from exc

        if not any(p.page_content.strip() for p in pages):
            raise PDFProcessingError("No text found in this PDF. It may be a scanned image (OCR is not supported).")

        # Tag every page so answers can cite the file, and chunks can be traced back.
        for page in pages:
            page.metadata.update(source=filename, document_id=record.id)

        # 2. Text Splitter: pages -> smaller chunks
        chunks = split_documents(pages)

        # 3. Embeddings + Vector Store
        chunk_ids = vector_service.add_chunks(chunks)
    except Exception:
        path.unlink(missing_ok=True)  # don't keep files for failed uploads
        raise

    record.stored_path = str(path)
    record.pages = len(pages)
    record.chunks = len(chunks)
    record.chunk_ids = chunk_ids
    document_repository.add(record)
    logger.info("Ingested %s: %d pages -> %d chunks", filename, record.pages, record.chunks)
    return record


def delete_document(document_id: str) -> None:
    record = document_repository.get(document_id)
    if record is None:
        raise DocumentNotFoundError(f"Document '{document_id}' not found.")

    if len(document_repository.list_all()) == 1:
        clear_all_documents()  # last one: simply wipe everything
        return

    vector_service.delete_chunks(record.chunk_ids)
    document_repository.delete(document_id)
    settings.uploads_dir.joinpath(f"{record.id}.pdf").unlink(missing_ok=True)
    logger.info("Deleted %s", record.filename)


def clear_all_documents() -> None:
    vector_service.clear()
    document_repository.clear()
    for pdf in settings.uploads_dir.glob("*.pdf"):
        pdf.unlink()
    logger.info("Cleared all documents")
