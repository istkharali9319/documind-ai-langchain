"""Convert internal objects (LangChain Documents, repository records) into API schemas."""
from langchain_core.documents import Document

from app.repositories.document_repository import DocumentRecord
from app.schemas.chat import SourceChunk
from app.schemas.document import DocumentItem


def format_sources(docs: list[Document]) -> list[SourceChunk]:
    return [
        SourceChunk(
            document_id=d.metadata.get("document_id", ""),
            source=d.metadata.get("source", "unknown"),
            page=d.metadata.get("page", 0) + 1,  # pypdf pages are 0-based; humans count from 1
            content=d.page_content,
        )
        for d in docs
    ]


def format_document(record: DocumentRecord) -> DocumentItem:
    return DocumentItem(
        id=record.id,
        filename=record.filename,
        pages=record.pages,
        chunks=record.chunks,
        uploaded_at=record.uploaded_at,
    )
