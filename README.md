# documind-ai-langchain

AI-powered PDF chatbot using Python, FastAPI, LangChain, OpenAI, and React.js with RAG-based question answering.

## AI PDF / Resume Chatbot (FastAPI + LangChain + OpenAI + React)

Upload a PDF (e.g. a resume) and ask questions about it using RAG.

```
PDF ─► PyPDFLoader ─► RecursiveCharacterTextSplitter ─► OpenAIEmbeddings ─► FAISS (saved to disk)
                                                                              │
question ─► Retriever (top 4 chunks) ─► ChatPromptTemplate ─► ChatOpenAI ─► answer + sources
```

| Part     | Folder      | URL |
|----------|-------------|-----|
| Backend  | `backend/`  | http://localhost:8010 (Swagger docs at `/docs`). See [backend/README.md](backend/README.md) |
| Frontend | `frontend/` | http://localhost:5190 (proxies `/api` to the backend) |

## Quick start
```bash
# Terminal 1 – backend
cd backend
python3.12 -m venv venv && source venv/bin/activate   # first time only
pip install -r requirements.txt                       # first time only
cp .env.example .env                                  # add OPENAI_API_KEY
uvicorn app.main:app --reload --port 8010

# Terminal 2 – frontend (Node 20.19+)
cd frontend
npm install                                           # first time only
npm run dev
```

## Frontend structure
```
frontend/src/
├── components/  FileUpload, ChatWindow, ChatMessage, ChatInput  (UI pieces)
├── pages/       ChatPage            (owns state, lays out the page)
├── hooks/       useChat             (chat state + send logic)
├── services/    api.js              (every HTTP call to the backend)
├── App.jsx, main.jsx, App.css, index.css
```
`frontend/.env` sets `VITE_API_URL=/api/v1`.
