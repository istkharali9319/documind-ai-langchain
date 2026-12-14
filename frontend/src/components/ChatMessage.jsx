import Markdown from 'react-markdown'

// One chat bubble. Assistant answers are Markdown and can show their sources.
export default function ChatMessage({ message }) {
  const { role, content, sources } = message

  return (
    <div className={`msg ${role}`}>
      {role === 'assistant' ? <Markdown>{content}</Markdown> : <p>{content}</p>}

      {sources?.length > 0 && (
        <details className="sources">
          <summary>Sources ({sources.length})</summary>
          {sources.map((s, i) => (
            <blockquote key={i}>
              <strong>
                {s.source}, page {s.page}
              </strong>
              <p>{s.content}</p>
            </blockquote>
          ))}
        </details>
      )}
    </div>
  )
}
