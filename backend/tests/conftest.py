"""
Shared test setup (pytest loads this file automatically).

Tests must be fast, free and work offline, so we replace OpenAI with
LangChain's built-in FAKE models:
  * DeterministicFakeEmbedding - same text always gives the same vector
  * FakeListChatModel          - returns the answers we give it, in order
Each test also gets its own temporary storage folder.
"""
import pytest
from fastapi.testclient import TestClient
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from app.core.config import settings
from app.langchain import chains
from app.main import app
from app.services import embedding_service
from app.services.vector_service import vector_service

FAKE_ANSWER = "- Python\n- FastAPI"


def make_pdf(lines: list[str]) -> bytes:
    """Build a tiny one-page PDF containing the given text lines."""
    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    body = "BT /F1 12 Tf 50 750 Td 16 TL " + " ".join(f"({esc(l)}) Tj T*" for l in lines) + " ET"
    objects = [
        "<</Type/Catalog/Pages 2 0 R>>",
        "<</Type/Pages/Kids[3 0 R]/Count 1>>",
        "<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 4 0 R>>>>/Contents 5 0 R>>",
        "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
        f"<</Length {len(body)}>>stream\n{body}\nendstream",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{obj}\nendobj\n".encode()
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer<</Size {len(objects) + 1}/Root 1 0 R>>\nstartxref\n{xref}\n%%EOF".encode()
    return out


@pytest.fixture
def resume_pdf() -> bytes:
    return make_pdf(
        [
            "Jane Doe - Senior Python Developer",
            "Skills: Python, FastAPI, Django, React, PostgreSQL",
            "Experience: Acme Corp (2020-2025) Lead Backend Engineer",
            "Education: B.Tech Computer Science, 2019",
        ]
    )


@pytest.fixture(autouse=True)
def isolated_app(tmp_path, monkeypatch):
    """Fresh temp storage + fake AI models for every test."""
    monkeypatch.setattr(settings, "storage_dir", tmp_path)
    monkeypatch.setattr(settings, "openai_api_key", "sk-test-fake")
    monkeypatch.setattr(embedding_service, "get_embeddings", lambda: DeterministicFakeEmbedding(size=64))
    monkeypatch.setattr(chains, "get_llm", lambda: FakeListChatModel(responses=[FAKE_ANSWER]))
    vector_service.unload()
    yield
    vector_service.unload()


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


@pytest.fixture
def uploaded(client, resume_pdf) -> dict:
    """Upload the sample resume and return the created document."""
    res = client.post("/api/v1/upload", files={"file": ("resume.pdf", resume_pdf, "application/pdf")})
    assert res.status_code == 201, res.text
    return res.json()["document"]
