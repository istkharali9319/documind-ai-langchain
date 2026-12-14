"""
Owns the ONE FAISS index used by the app: add chunks, delete a document's
chunks, clear everything. Every change is saved to storage/vector_store/.
"""
import logging
import threading
import uuid

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.core.config import settings
from app.langchain.vector_store import (
    create_vector_store,
    delete_saved_vector_store,
    load_vector_store,
    save_vector_store,
)
from app.services import embedding_service

logger = logging.getLogger(__name__)


class VectorService:
    def __init__(self) -> None:
        self._store: FAISS | None = None
        self._loaded = False
        self._lock = threading.RLock()  # requests may run in parallel threads

    def get_store(self) -> FAISS | None:
        """Return the index, loading it from disk the first time it's needed."""
        with self._lock:
            if not self._loaded:
                self._store = load_vector_store(settings.vector_store_dir, embedding_service.get_embedding_model())
                self._loaded = True
                if self._store is not None:
                    logger.info("Loaded saved FAISS index (%d vectors)", self._store.index.ntotal)
            return self._store

    def add_chunks(self, chunks: list[Document]) -> list[str]:
        """Embed + store chunks. Returns the ids given to them (used for deletion)."""
        ids = [uuid.uuid4().hex for _ in chunks]
        with self._lock:
            store = self.get_store()
            if store is None:
                self._store = create_vector_store(chunks, embedding_service.get_embedding_model(), ids)
            else:
                store.add_documents(chunks, ids=ids)
            save_vector_store(self._store, settings.vector_store_dir)
        return ids

    def delete_chunks(self, ids: list[str]) -> None:
        with self._lock:
            store = self.get_store()
            if store is None or not ids:
                return
            store.delete(ids)
            save_vector_store(store, settings.vector_store_dir)

    def clear(self) -> None:
        with self._lock:
            self._store = None
            self._loaded = True
            delete_saved_vector_store(settings.vector_store_dir)

    def unload(self) -> None:
        """Forget the in-memory index so it's re-read from disk (used by tests)."""
        with self._lock:
            self._store = None
            self._loaded = False


vector_service = VectorService()
