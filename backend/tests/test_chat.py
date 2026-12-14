"""Chat endpoint: validation and the full RAG flow (with fake models)."""
from tests.conftest import FAKE_ANSWER


def test_chat_before_upload_returns_400(client):
    res = client.post("/api/v1/chat", json={"question": "What are the skills?"})
    assert res.status_code == 400
    assert "upload a PDF" in res.json()["detail"]


def test_blank_question_is_rejected(client):
    res = client.post("/api/v1/chat", json={"question": "   "})
    assert res.status_code == 422


def test_missing_question_is_rejected(client):
    assert client.post("/api/v1/chat", json={}).status_code == 422


def test_chat_returns_answer_and_sources(client, uploaded):
    res = client.post("/api/v1/chat", json={"question": "What are the skills?"})
    assert res.status_code == 200, res.text

    body = res.json()
    assert body["answer"] == FAKE_ANSWER
    assert len(body["sources"]) >= 1
    source = body["sources"][0]
    assert source["source"] == "resume.pdf"
    assert source["page"] == 1  # shown 1-based
    assert source["document_id"] == uploaded["id"]
    assert "Python" in source["content"]
