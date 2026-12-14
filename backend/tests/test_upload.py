"""Upload endpoint: happy path, input validation, persistence and deletion."""
from app.core.config import settings


def test_upload_pdf_creates_document(client, uploaded):
    assert uploaded["filename"] == "resume.pdf"
    assert uploaded["pages"] == 1
    assert uploaded["chunks"] >= 1
    # The PDF and the FAISS index were saved to storage.
    assert (settings.uploads_dir / f"{uploaded['id']}.pdf").exists()
    assert (settings.vector_store_dir / "index.faiss").exists()

    docs = client.get("/api/v1/documents").json()["documents"]
    assert [d["id"] for d in docs] == [uploaded["id"]]


def test_rejects_non_pdf_extension(client):
    res = client.post("/api/v1/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert res.status_code == 400
    assert res.json()["detail"] == "Only PDF files are allowed."


def test_rejects_fake_pdf_content(client):
    res = client.post("/api/v1/upload", files={"file": ("fake.pdf", b"not really a pdf", "application/pdf")})
    assert res.status_code == 400
    assert res.json()["detail"] == "This file is not a valid PDF."


def test_rejects_empty_file(client):
    res = client.post("/api/v1/upload", files={"file": ("empty.pdf", b"", "application/pdf")})
    assert res.status_code == 400


def test_rejects_too_large_file(client, monkeypatch, resume_pdf):
    monkeypatch.setattr(settings, "max_upload_size_mb", 0)  # any file is now too big
    res = client.post("/api/v1/upload", files={"file": ("resume.pdf", resume_pdf, "application/pdf")})
    assert res.status_code == 413


def test_missing_api_key_returns_503(client, monkeypatch, resume_pdf):
    monkeypatch.setattr(settings, "openai_api_key", None)
    res = client.post("/api/v1/upload", files={"file": ("resume.pdf", resume_pdf, "application/pdf")})
    assert res.status_code == 503


def test_delete_one_document(client, uploaded, resume_pdf):
    second = client.post(
        "/api/v1/upload", files={"file": ("other.pdf", resume_pdf, "application/pdf")}
    ).json()["document"]

    assert client.delete(f"/api/v1/documents/{uploaded['id']}").status_code == 204
    remaining = client.get("/api/v1/documents").json()["documents"]
    assert [d["id"] for d in remaining] == [second["id"]]


def test_delete_unknown_document_returns_404(client):
    assert client.delete("/api/v1/documents/does-not-exist").status_code == 404


def test_clear_all_documents(client, uploaded):
    assert client.delete("/api/v1/documents").status_code == 204
    assert client.get("/api/v1/documents").json()["documents"] == []
    assert not (settings.vector_store_dir / "index.faiss").exists()
