"""Response models for uploading and listing documents."""
from datetime import datetime

from pydantic import BaseModel


class DocumentItem(BaseModel):
    id: str
    filename: str
    pages: int
    chunks: int
    uploaded_at: datetime


class UploadResponse(BaseModel):
    document: DocumentItem
    message: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentItem]
