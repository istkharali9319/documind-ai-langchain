"""
App settings, loaded once from environment variables / the backend/.env file.

Every other file imports `settings` from here instead of reading os.environ
directly, so all configuration lives in one place and is type-checked.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder (this file is backend/app/core/config.py). Using an absolute
# path means .env is found no matter which folder you start uvicorn from.
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # General
    app_name: str = "AI PDF Chatbot"
    app_version: str = "0.2.0"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # OpenAI. Optional so the app still starts without a key; endpoints that
    # need OpenAI return a clear 503 error instead.
    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    # Frontend URL(s) allowed to call this API (React dev server).
    cors_origins: list[str] = ["http://localhost:5190"]

    # Upload limits
    max_upload_size_mb: int = 20

    # RAG tuning (see app/langchain/text_splitter.py and retriever.py)
    chunk_size: int = 1000
    chunk_overlap: int = 200
    retriever_k: int = 4

    # Where uploaded PDFs, the FAISS index and document records are saved.
    storage_dir: Path = BACKEND_DIR / "storage"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def uploads_dir(self) -> Path:
        return self.storage_dir / "uploads"

    @property
    def vector_store_dir(self) -> Path:
        return self.storage_dir / "vector_store"

    @property
    def documents_db_path(self) -> Path:
        return self.storage_dir / "documents.json"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
