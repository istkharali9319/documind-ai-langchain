import { useCallback, useState } from 'react'
import { askQuestion } from '../services/api'

// Keeps the chat state (messages + loading) and the logic to send a question.
// Components just call `send(text)` and render `messages`.
export default function useChat() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const send = useCallback(
    async (question) => {
      const text = question.trim()
      if (!text || loading) return

      setMessages((m) => [...m, { role: 'user', content: text }])
      setLoading(true)
      try {
        const res = await askQuestion(text)
        setMessages((m) => [...m, { role: 'assistant', content: res.answer, sources: res.sources }])
      } catch (err) {
        setMessages((m) => [...m, { role: 'error', content: err.message }])
      } finally {
        setLoading(false)
      }
    },
    [loading],
  )

  const reset = useCallback(() => setMessages([]), [])

  return { messages, loading, send, reset }
}
