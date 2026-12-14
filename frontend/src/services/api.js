// All calls to the FastAPI backend live here, so components stay simple.
const BASE_URL = import.meta.env.VITE_API_URL ?? '/api/v1'

// Turn FastAPI error bodies ({detail: "..."} or a validation list) into one readable message.
async function handle(response) {
  if (response.ok) {
    return response.status === 204 ? null : response.json()
  }
  let message = `Request failed (${response.status})`
  try {
    const body = await response.json()
    if (typeof body.detail === 'string') message = body.detail
    else if (Array.isArray(body.detail)) message = body.detail.map((d) => d.msg).join(', ')
  } catch {
    // body was not JSON; keep the default message
  }
  throw new Error(message)
}

async function request(path, options) {
  let response
  try {
    response = await fetch(`${BASE_URL}${path}`, options)
  } catch {
    throw new Error('Cannot reach the backend. Is the FastAPI server running on port 8010?')
  }
  return handle(response)
}

export function uploadPdf(file) {
  const form = new FormData()
  form.append('file', file)
  return request('/upload', { method: 'POST', body: form })
}

export function listDocuments() {
  return request('/documents')
}

export function deleteDocument(id) {
  return request(`/documents/${encodeURIComponent(id)}`, { method: 'DELETE' })
}

export function clearDocuments() {
  return request('/documents', { method: 'DELETE' })
}

export function askQuestion(question) {
  return request('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
}
