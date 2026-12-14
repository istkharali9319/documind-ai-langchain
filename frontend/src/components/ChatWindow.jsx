import { useEffect, useRef } from 'react'
import ChatInput from './ChatInput'
import ChatMessage from './ChatMessage'

const SUGGESTIONS = [
  'Summarize this resume in 3 lines',
  'What are the key technical skills?',
  'List the work experience with dates',
  'What is the education background?',
  'Is this candidate a good fit for a Python backend role?',
]

// Right panel: message list, suggested questions, and the input box.
export default function ChatWindow({ messages, loading, onSend, hasDocuments }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  return (
    <section className="chat">
      <h2>2. Ask questions</h2>

      <div className="messages">
        {messages.length === 0 && (
          <div className="empty">
            <p className="muted">
              {hasDocuments
                ? 'Try one of these, or type your own question:'
                : 'Upload a resume first, then ask anything about it.'}
            </p>
            {hasDocuments && (
              <div className="chips">
                {SUGGESTIONS.map((s) => (
                  <button key={s} className="chip" onClick={() => onSend(s)}>
                    {s}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {messages.map((m, i) => (
          <ChatMessage key={i} message={m} />
        ))}

        {loading && (
          <div className="msg assistant">
            <span className="typing">Thinking…</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <ChatInput
        onSend={onSend}
        disabled={!hasDocuments || loading}
        placeholder={hasDocuments ? 'Ask about the resume…' : 'Upload a PDF to start'}
      />
    </section>
  )
}
