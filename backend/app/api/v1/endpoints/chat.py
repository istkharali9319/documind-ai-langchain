"""POST /api/v1/chat - ask a question about the uploaded documents."""
from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import answer_question

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return await run_in_threadpool(answer_question, request.question)
