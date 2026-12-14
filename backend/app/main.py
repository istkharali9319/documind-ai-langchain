"""
Entry point of the FastAPI application.

Creates the app, sets up logging and storage folders, enables CORS for the
React frontend, mounts the v1 API, and turns errors into clean JSON.
"""
import logging
from contextlib import asynccontextmanager

import openai
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logging import setup_logging

setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup.
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_store_dir.mkdir(parents=True, exist_ok=True)
    if not settings.openai_api_key:
        logger.warning("OPENAI_API_KEY is not set: upload and chat will return 503.")
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Upload PDFs and chat with them using LangChain + OpenAI (RAG).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


# ---------- Error handlers: services raise, these translate to HTTP ----------

@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(openai.OpenAIError)
async def openai_error_handler(request: Request, exc: openai.OpenAIError) -> JSONResponse:
    logger.warning("OpenAI error on %s: %s", request.url.path, exc)
    if isinstance(exc, openai.AuthenticationError):
        status, detail = 502, "OpenAI rejected the API key. Check OPENAI_API_KEY in backend/.env."
    elif isinstance(exc, openai.RateLimitError):
        status, detail = 429, "OpenAI rate limit or quota reached. Try again later."
    else:
        status, detail = 502, "The AI service failed. Please try again."
    return JSONResponse(status_code=status, content={"detail": detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


@app.get("/", include_in_schema=False)
def root() -> dict:
    return {"message": f"{settings.app_name} is running. Open /docs for the API docs."}
