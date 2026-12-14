import { useCallback, useEffect, useState } from 'react'
import ChatWindow from '../components/ChatWindow'
import FileUpload from '../components/FileUpload'
import useChat from '../hooks/useChat'
import { clearDocuments, deleteDocument, listDocuments } from '../services/api'

// The main page: owns the document list and the chat, and lays out both panels.
export default function ChatPage() {
  const [documents, setDocuments] = useState([])
  const [pageError, setPageError] = useState('')
  const { messages, loading, send, reset } = useChat()

  const refreshDocuments = useCallback(async () => {
    try {
      const data = await listDocuments()
      setDocuments(data.documents)
      setPageError('')
    } catch (err) {
      setPageError(err.message)
    }
  }, [])

  // Load documents saved on the server (they survive a backend restart).
  useEffect(() => {
    let ignore = false
    listDocuments()
      .then((data) => !ignore && setDocuments(data.documents))
      .catch((err) => !ignore && setPageError(err.message))
    return () => {
      ignore = true
    }
  }, [])

  async function handleDelete(id) {
    try {
      await deleteDocument(id)
      await refreshDocuments()
    } catch (err) {
      setPageError(err.message)
    }
  }

  async function handleClear() {
    try {
      await clearDocuments()
      reset()
      await refreshDocuments()
    } catch (err) {
      setPageError(err.message)
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Resume Chatbot</h1>
        <p className="muted">Upload a PDF and ask questions. Powered by LangChain RAG + OpenAI.</p>
      </header>

      {pageError && <p className="alert error">{pageError}</p>}

      <main className="layout">
        <FileUpload
          documents={documents}
          onUploaded={refreshDocuments}
          onDelete={handleDelete}
          onClear={handleClear}
        />
        <ChatWindow messages={messages} loading={loading} onSend={send} hasDocuments={documents.length > 0} />
      </main>
    </div>
  )
}
