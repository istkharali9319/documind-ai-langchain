"""Request/response models for the chat endpoint."""
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000, examples=["What are this candidate's top skills?"])

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Question cannot be empty.")
        return value


class SourceChunk(BaseModel):
    document_id: str
    source: str
    page: int
    content: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
