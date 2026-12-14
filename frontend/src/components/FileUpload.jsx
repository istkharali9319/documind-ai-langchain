import { useRef, useState } from 'react'
import { uploadPdf } from '../services/api'

const MAX_MB = 20

// Left panel: drag-and-drop / pick a PDF, then list uploaded documents.
export default function FileUpload({ documents, onUploaded, onDelete, onClear }) {
  const inputRef = useRef(null)
  const [uploading, setUploading] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  async function handleFile(file) {
    setError('')
    setSuccess('')
    if (!file) return

    // Quick checks in the browser (the backend checks again; never trust the client alone).
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please choose a PDF file.')
      return
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setError(`File is larger than ${MAX_MB} MB.`)
      return
    }

    setUploading(true)
    try {
      const result = await uploadPdf(file)
      setSuccess(result.message)
      onUploaded()
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  return (
    <aside className="panel">
      <h2>1. Upload your resume</h2>

      <div
        className={`dropzone ${dragging ? 'dragging' : ''} ${uploading ? 'busy' : ''}`}
        onClick={() => !uploading && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault()
          setDragging(false)
          if (!uploading) handleFile(e.dataTransfer.files[0])
        }}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
      >
        {uploading ? (
          <>
            <span className="spinner" />
            <p>Reading, splitting and embedding…</p>
          </>
        ) : (
          <>
            <p className="dropzone-title">Drop a PDF here</p>
            <p className="muted">or click to browse (max {MAX_MB} MB)</p>
          </>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          hidden
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </div>

      {error && <p className="alert error">{error}</p>}
      {success && <p className="alert success">{success}</p>}

      <h3>Documents ({documents.length})</h3>
      {documents.length === 0 ? (
        <p className="muted">Nothing uploaded yet.</p>
      ) : (
        <>
          <ul className="doc-list">
            {documents.map((d) => (
              <li key={d.id}>
                <div className="doc-info">
                  <span className="doc-name">📄 {d.filename}</span>
                  <span className="muted small">
                    {d.pages} page{d.pages > 1 ? 's' : ''} · {d.chunks} chunks
                  </span>
                </div>
                <button className="icon-btn" title={`Remove ${d.filename}`} onClick={() => onDelete(d.id)}>
                  ✕
                </button>
              </li>
            ))}
          </ul>
          <button className="btn-secondary" onClick={onClear}>
            Clear all documents
          </button>
        </>
      )}
    </aside>
  )
}
