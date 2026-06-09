/**
 * src/api/client.js
 *
 * SSE PROTOCOL (backend → frontend):
 *   Content token:  "data: <base64>\n\n"   → decode with atob()
 *   Type marker:    "data: [TYPE:spec]\n\n" → pass raw to onTypeChange
 *   Done:           "data: [DONE]\n\n"      → call onDone, cancel stream
 *   Error:          "data: [ERROR]msg\n\n"  → call onError with message
 *
 * FIX — double-decode bug:
 *   Previously streamArtifact and streamChat called decodeToken() inside
 *   their own onPayload wrapper AND readSSEStream was also decoding.
 *   Now: readSSEStream passes raw payload to onPayload.
 *   Each caller (streamArtifact, streamAllArtifacts, streamChat) is
 *   responsible for calling decodeToken() exactly once on real tokens.
 *
 * FIX — [ERROR] slice offset:
 *   Was: payload.slice(7) → skipped "[ERROR]" (7 chars) but left the space.
 *   Now: payload.slice(8) → correctly skips "[ERROR] " (8 chars).
 */

const BASE = '/api'

// ── REST helpers ──────────────────────────────────────────────────────────────

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

/** Decode a base64-encoded SSE token back to the original UTF-8 string. */
function decodeToken(b64) {
  try {
    // atob handles ASCII base64; decodeURIComponent(escape()) handles UTF-8
    return decodeURIComponent(escape(atob(b64)))
  } catch {
    return b64   // fallback: return as-is if not valid base64
  }
}

// ── REST API ──────────────────────────────────────────────────────────────────

export const api = {
  health:         ()         => request('/health'),
  listProjects:   ()         => request('/projects'),
  getProject:     (id)       => request(`/projects/${id}`),
  createProject:  (data)     => request('/projects',    { method: 'POST',   body: JSON.stringify(data) }),
  updateProject:  (id, data) => request(`/projects/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteProject:  (id)       => request(`/projects/${id}`, { method: 'DELETE' }),
  listArtifacts:  (pid)           => request(`/projects/${pid}/artifacts`),
  getArtifact:    (pid, type)     => request(`/artifacts/${pid}/${type}`),
  deleteArtifact: (pid, type)     => request(`/artifacts/${pid}/${type}`, { method: 'DELETE' }),
  listModels:     ()         => request('/generate/models'),
  ollamaHealth:   ()         => request('/generate/health'),
  getChatHistory: (pid)      => request(`/chat/${pid}`),
  clearChat:      (pid)      => request(`/chat/${pid}`, { method: 'DELETE' }),
  exportMarkdown: (pid)      => `${BASE}/export/${pid}/markdown`,
  exportZip:      (pid)      => `${BASE}/export/${pid}/zip`,
}

// ── SSE streaming ─────────────────────────────────────────────────────────────

/**
 * Stream a single artifact generation.
 * onToken receives the decoded string token.
 */
export async function streamArtifact({
  projectId, requirement, model, artifactType,
  onToken, onDone, onError,
}) {
  let res
  try {
    res = await fetch(`${BASE}/generate/artifact`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        project_id:    projectId,
        requirement,
        model,
        artifact_type: artifactType,
      }),
    })
  } catch (err) {
    onError?.(`Network error: ${err.message}`)
    return
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    onError?.(err.detail || `HTTP ${res.status}`)
    return
  }

  // readSSEStream gives us raw payload — we decode base64 here
  await readSSEStream(res.body,
    (payload) => onToken?.(decodeToken(payload)),
    onDone,
    onError,
  )
}

/**
 * Stream all artifacts sequentially.
 * onTypeChange receives the raw type string (e.g. "schema").
 * onToken receives the decoded string token.
 */
export async function streamAllArtifacts({
  projectId, requirement, model,
  onToken, onTypeChange, onDone, onError,
}) {
  let res
  try {
    res = await fetch(`${BASE}/generate/all`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project_id: projectId, requirement, model }),
    })
  } catch (err) {
    onError?.(`Network error: ${err.message}`)
    return
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    onError?.(err.detail || `HTTP ${res.status}`)
    return
  }

  await readSSEStream(res.body,
    (payload) => {
      if (payload.startsWith('[TYPE:') && payload.endsWith(']')) {
        // Type marker — pass raw artifact type to caller
        onTypeChange?.(payload.slice(6, -1))
      } else {
        // Content token — decode base64 once
        onToken?.(decodeToken(payload))
      }
    },
    onDone,
    onError,
  )
}

/**
 * Stream a chat message response.
 * onToken receives the decoded string token.
 */
export async function streamChat({ projectId, content, onToken, onDone, onError }) {
  let res
  try {
    res = await fetch(`${BASE}/chat/${projectId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content }),
    })
  } catch (err) {
    onError?.(`Network error: ${err.message}`)
    return
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    onError?.(err.detail || `HTTP ${res.status}`)
    return
  }

  // readSSEStream gives raw payload — decode base64 here
  await readSSEStream(res.body,
    (payload) => onToken?.(decodeToken(payload)),
    onDone,
    onError,
  )
}

// ── Internal SSE frame reader ─────────────────────────────────────────────────

/**
 * Reads a Server-Sent Events stream from a ReadableStream body.
 *
 * Splits on "\n\n" (SSE event separator).
 * Each event's first "data: " line is extracted as the raw payload.
 * Calls onPayload with the raw payload string — callers decode as needed.
 * Calls onDone when "[DONE]" is received.
 * Calls onError when "[ERROR]..." is received (strips "[ERROR] " prefix).
 */
async function readSSEStream(body, onPayload, onDone, onError) {
  const reader  = body.getReader()
  const decoder = new TextDecoder()
  let   buffer  = ''

  try {
    while (true) {
      const { value, done } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })

      // SSE events are separated by double newline
      const events = buffer.split('\n\n')
      buffer = events.pop() ?? ''   // last chunk may be incomplete — keep in buffer

      for (const event of events) {
        // Find the "data: " line (ignore empty events / comment lines)
        const dataLine = event.split('\n').find(l => l.startsWith('data: '))
        if (!dataLine) continue

        const payload = dataLine.slice(6)   // strip "data: " prefix (6 chars)

        if (payload === '[DONE]') {
          onDone?.()
          reader.cancel()
          return
        }

        if (payload.startsWith('[ERROR]')) {
          // "[ERROR] " is 8 chars — slice(8) gets the message
          onError?.(payload.slice(8).trim() || 'Unknown error')
          reader.cancel()
          return
        }

        onPayload?.(payload)
      }
    }
  } catch (err) {
    onError?.(err.message)
  }
}