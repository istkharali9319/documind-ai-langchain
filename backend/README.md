# Backend – FastAPI + LangChain

## Setup & run
```bash
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # add your OPENAI_API_KEY
uvicorn app.main:app --reload --port 8010
```
Always start it from `backend/` with `uvicorn app.main:app`. Running `python app/main.py`
directly would let the `app/langchain/` folder shadow the real `langchain` library.

## Tests (no OpenAI key or internet needed – fake models are used)
```bash
python -m pytest -q
```

## How the code is organised (each layer only calls the one below it)
```
api/v1/endpoints/  HTTP only: read request, call a service, return a schema
services/          the app's logic (upload pipeline, retrieval, chat)
langchain/         thin wrappers, one per LangChain concept
prompts/           prompt templates
repositories/      document records saved in storage/documents.json
schemas/           Pydantic request/response models
utils/             file validation, response formatting
core/              settings, logging, app exceptions
storage/           uploads/ (PDFs), vector_store/ (FAISS index) – created at runtime
```

| LangChain concept | File |
|---|---|
| Document Loader | `app/langchain/loaders.py` |
| Text Splitter   | `app/langchain/text_splitter.py` |
| Embeddings      | `app/langchain/embeddings.py` |
| Vector Store    | `app/langchain/vector_store.py` |
| Retriever       | `app/langchain/retriever.py` |
| Prompt Template | `app/prompts/qa_prompt.py` |
| LLM + Chain     | `app/langchain/chains.py` |
| RAG (all together) | `app/services/chat_service.py` |

## API (prefix `/api/v1`)
| Method | Path                    | Body                          | Purpose |
|--------|-------------------------|-------------------------------|---------|
| GET    | `/health`               | –                             | Is the API up? Is the key loaded? |
| POST   | `/upload`               | multipart `file` (PDF ≤ 20MB) | Load, split, embed and index a PDF |
| GET    | `/documents`            | –                             | List uploaded documents |
| DELETE | `/documents/{id}`       | –                             | Remove one document |
| DELETE | `/documents`            | –                             | Remove all documents |
| POST   | `/chat`                 | `{"question": "..."}`         | Ask a question (RAG) |

```bash
curl -F "file=@resume.pdf" http://localhost:8010/api/v1/upload
curl -X POST http://localhost:8010/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{"question": "What are the key skills?"}'
```

Errors always look like `{"detail": "message"}`: 400 bad input, 404 unknown document,
413 file too large, 422 unreadable PDF / invalid body, 429 OpenAI rate limit,
502 OpenAI error, 503 missing API key.
