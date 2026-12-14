"""
Collects every v1 endpoint into one router. main.py mounts it at /api/v1.
A future /api/v2 can live next to it without breaking existing clients.
"""
from fastapi import APIRouter
from pydantic import BaseModel

from app.api.v1.endpoints import chat, documents, upload
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(upload.router)
api_router.include_router(documents.router)
api_router.include_router(chat.router)


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    openai_key_configured: bool


@api_router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        openai_key_configured=bool(settings.openai_api_key),
    )
