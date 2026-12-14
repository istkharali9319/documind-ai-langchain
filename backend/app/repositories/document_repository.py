"""
Document records (id, file name, page count, chunk ids, ...) saved in
storage/documents.json.

A "repository" hides HOW data is stored. Services call add/get/list/delete
and don't care whether it is a JSON file (as here) or a real database later.
"""
import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field

from app.core.config import settings


class DocumentRecord(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    filename: str
    stored_path: str
    pages: int
    chunks: int
    chunk_ids: list[str]  # ids of this document's vectors in FAISS (needed to delete them)
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DocumentRepository:
    def __init__(self) -> None:
        self._lock = threading.Lock()

    @property
    def _path(self) -> Path:
        # Read from settings each time so tests can point storage elsewhere.
        return settings.documents_db_path

    def _read(self) -> list[DocumentRecord]:
        if not self._path.exists():
            return []
        data = json.loads(self._path.read_text(encoding="utf-8"))
        return [DocumentRecord.model_validate(item) for item in data]

    def _write(self, records: list[DocumentRecord]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(json.dumps([r.model_dump(mode="json") for r in records], indent=2), encoding="utf-8")
        tmp.replace(self._path)  # atomic: never leaves a half-written file

    def list_all(self) -> list[DocumentRecord]:
        with self._lock:
            return self._read()

    def get(self, document_id: str) -> DocumentRecord | None:
        return next((r for r in self.list_all() if r.id == document_id), None)

    def add(self, record: DocumentRecord) -> DocumentRecord:
        with self._lock:
            records = self._read()
            records.append(record)
            self._write(records)
        return record

    def delete(self, document_id: str) -> None:
        with self._lock:
            self._write([r for r in self._read() if r.id != document_id])

    def clear(self) -> None:
        with self._lock:
            self._path.unlink(missing_ok=True)


document_repository = DocumentRepository()
