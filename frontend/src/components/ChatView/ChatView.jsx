/**
 * src/components/ChatView/ChatView.jsx
 * Chat interface with streaming AI responses and message history.
 */
import { useState, useRef, useEffect } from 'react'
import { Send, Trash2, Bot, User } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useChat } from '../../hooks/useChat'

export default function ChatView() {
  const { messages, sendMessage, clearHistory, isStreaming, error } = useChat()
  const [input, setInput] = useState('')
  const bottomRef = useRef(null)

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function handleSend(e) {
    e.preventDefault()
    if (!input.trim() || isStreaming) return
    const msg = input.trim()
    setInput('')
    await sendMessage(msg)
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend(e)
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-700">
        <span className="text-sm font-medium text-gray-300">AI Assistant</span>
        <button
          onClick={clearHistory}
          className="text-xs text-gray-500 hover:text-red-400 flex items-center gap-1 transition-colors"
          title="Clear chat history"
        >
          <Trash2 size={13} /> Clear
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 text-sm mt-8">
            <Bot size={32} className="mx-auto mb-2 opacity-30" />
            <p>Ask me anything about your project spec,</p>
            <p>architecture decisions, or implementation details.</p>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="shrink-0 w-7 h-7 bg-brand-600 rounded-full flex items-center justify-center mt-0.5">
                <Bot size={14} className="text-white" />
              </div>
            )}
            <div className={`max-w-[85%] rounded-xl px-4 py-3 text-sm ${
              msg.role === 'user'
                ? 'bg-brand-600 text-white ml-auto'
                : 'bg-gray-800 text-gray-100'
            }`}>
              {msg.role === 'assistant' ? (
                <div className="prose prose-invert prose-sm max-w-none
                                prose-code:text-brand-300 prose-pre:bg-gray-900">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {msg.content || '▌'}
                  </ReactMarkdown>
                </div>
              ) : (
                <p className="whitespace-pre-wrap">{msg.content}</p>
              )}
            </div>
            {msg.role === 'user' && (
              <div className="shrink-0 w-7 h-7 bg-gray-600 rounded-full flex items-center justify-center mt-0.5">
                <User size={14} className="text-white" />
              </div>
            )}
          </div>
        ))}

        {error && (
          <div className="bg-red-900/40 border border-red-700 text-red-300 text-xs px-3 py-2 rounded">
            Error: {error}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSend} className="border-t border-gray-700 p-3 flex gap-2">
        <textarea
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about your spec, architecture, or code... (Enter to send, Shift+Enter for newline)"
          rows={2}
          className="flex-1 bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-sm
                     text-white placeholder-gray-500 resize-none focus:outline-none focus:border-brand-400"
        />
        <button
          type="submit"
          disabled={isStreaming || !input.trim()}
          className="self-end bg-brand-500 hover:bg-brand-600 disabled:opacity-40 disabled:cursor-not-allowed
                     text-white p-2.5 rounded-lg transition-colors"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  )
}
