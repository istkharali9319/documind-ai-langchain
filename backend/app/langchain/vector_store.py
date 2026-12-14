"""
VECTOR STORE
------------
A database of (vector, chunk) pairs that can answer one question very fast:
"which chunks have vectors closest to this question's vector?"

FAISS (by Meta) keeps the index in memory. We also save it to
storage/vector_store/ (index.faiss + index.pkl) so it survives a restart.
"""
import logging
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

logger = logging.getLogger(__name__)

INDEX_FILE = "index.faiss"


def create_vector_store(chunks: list[Document], embeddings: Embeddings, ids: list[str]) -> FAISS:
    """Embed every chunk (calls the embedding model) and build a new index."""
    return FAISS.from_documents(chunks, embeddings, ids=ids)


def save_vector_store(store: FAISS, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    store.save_local(str(folder))


def load_vector_store(folder: Path, embeddings: Embeddings) -> FAISS | None:
    """Load a saved index, or return None if nothing was saved yet."""
    if not (folder / INDEX_FILE).exists():
        return None
    # FAISS stores document data with pickle. Only load files YOUR app wrote.
    return FAISS.load_local(str(folder), embeddings, allow_dangerous_deserialization=True)


def delete_saved_vector_store(folder: Path) -> None:
    for name in (INDEX_FILE, "index.pkl"):
        (folder / name).unlink(missing_ok=True)
