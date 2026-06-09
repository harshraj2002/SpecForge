/**
 * src/hooks/useChat.js
 *
 * FIX — streaming tokens are now decoded in client.js (base64),
 * so this hook just concatenates them directly.
 *
 * FIX — removed the post-stream `getChatHistory` reload that caused a
 * flicker: the optimistic message IDs are replaced by a stable server
 * reload only after [DONE], which is correct, but we guard against the
 * race where the project changes mid-stream.
 */
import { useState, useCallback, useEffect, useRef } from 'react'
import { api, streamChat } from '../api/client'
import { useApp } from '../context/AppContext'

export function useChat() {
  const { state } = useApp()

  const [messages,    setMessages]    = useState([])
  const [isStreaming, setIsStreaming] = useState(false)
  const [error,       setError]       = useState(null)

  const projectIdRef = useRef(state.activeProject?.id)
  projectIdRef.current = state.activeProject?.id

  const projectId = state.activeProject?.id

  // Load history whenever the active project changes
  useEffect(() => {
    if (!projectId) {
      setMessages([])
      return
    }
    api.getChatHistory(projectId)
      .then(setMessages)
      .catch(() => setMessages([]))
  }, [projectId])

  const sendMessage = useCallback(async (content) => {
    const pid = projectIdRef.current
    if (!pid || !content.trim()) return

    setError(null)

    // Optimistic user message
    const userMsg = {
      id:         `opt-user-${Date.now()}`,
      role:       'user',
      content,
      created_at: new Date().toISOString(),
    }
    const assistantId = `opt-assistant-${Date.now()}`
    const assistantMsg = {
      id:         assistantId,
      role:       'assistant',
      content:    '',
      created_at: new Date().toISOString(),
    }

    setMessages(prev => [...prev, userMsg, assistantMsg])
    setIsStreaming(true)

    await streamChat({
      projectId: pid,
      content,
      onToken: (token) => {
        setMessages(prev =>
          prev.map(m =>
            m.id === assistantId
              ? { ...m, content: m.content + token }
              : m
          )
        )
      },
      onDone: () => {
        setIsStreaming(false)
        // Replace optimistic messages with server-persisted ones
        // Only if the user hasn't switched projects during streaming
        if (projectIdRef.current === pid) {
          api.getChatHistory(pid)
            .then(setMessages)
            .catch(() => {})
        }
      },
      onError: (msg) => {
        setError(msg)
        setIsStreaming(false)
        // Remove the empty assistant bubble on error
        setMessages(prev => prev.filter(m => m.id !== assistantId))
      },
    })
  }, [])

  const clearHistory = useCallback(async () => {
    const pid = projectIdRef.current
    if (!pid) return
    await api.clearChat(pid).catch(() => {})
    setMessages([])
    setError(null)
  }, [])

  return { messages, sendMessage, clearHistory, isStreaming, error }
}
