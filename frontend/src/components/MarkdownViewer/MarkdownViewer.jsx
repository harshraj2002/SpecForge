/**
 * src/components/MarkdownViewer/MarkdownViewer.jsx
 *
 * FIX — Folder structure (tree ASCII) was collapsing into one line because:
 *   1. The `code` component rendered a bare <div> instead of <pre><code>,
 *      so white-space:pre was never applied.
 *   2. Tailwind prose's `prose-pre` overrides were not reaching the block
 *      because the <pre> element was never in the DOM.
 *
 * Fix: the `pre` component now renders a proper <pre> with
 *   white-space: pre  (preserves all spaces + newlines)
 *   overflow-x: auto  (horizontal scroll for wide trees)
 *   font-family: monospace
 * The `code` component inside it renders a plain <code> with no wrapping div.
 */
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Copy, Check, Trash2 } from 'lucide-react'

export default function MarkdownViewer({ content, onClear, className = '' }) {
  const [copied,   setCopied]   = useState(false)
  const [clearing, setClearing] = useState(false)

  function handleCopy() {
    navigator.clipboard.writeText(content || '')
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  async function handleClear() {
    if (!onClear) return
    if (!confirm('Clear this artifact? You can regenerate it any time.')) return
    setClearing(true)
    await onClear()
    setClearing(false)
  }

  if (!content) {
    return (
      <div className={`flex items-center justify-center h-40 text-gray-500 text-sm ${className}`}>
        No content generated yet. Enter a requirement and click Generate.
      </div>
    )
  }

  return (
    <div className={`relative ${className}`}>

      {/* ── Action buttons ─────────────────────────────────────── */}
      <div className="absolute top-3 right-3 z-10 flex gap-1.5">
        {onClear && (
          <button
            onClick={handleClear}
            disabled={clearing}
            title="Clear artifact"
            className="flex items-center gap-1 text-xs bg-gray-800 hover:bg-red-900/60
                       border border-gray-700 hover:border-red-700
                       text-gray-400 hover:text-red-300
                       px-2 py-1 rounded transition-colors disabled:opacity-40"
          >
            <Trash2 size={11} />
            {clearing ? 'Clearing…' : 'Clear'}
          </button>
        )}
        <button
          onClick={handleCopy}
          title="Copy to clipboard"
          className="flex items-center gap-1 text-xs bg-gray-700 hover:bg-gray-600
                     text-gray-300 hover:text-white px-2 py-1 rounded transition-colors"
        >
          {copied ? <Check size={11} /> : <Copy size={11} />}
          {copied ? 'Copied!' : 'Copy'}
        </button>
      </div>

      {/* ── Rendered markdown ───────────────────────────────────── */}
      <div className="prose prose-invert prose-sm max-w-none px-5 py-5 pt-10
                      prose-headings:text-white prose-headings:font-semibold
                      prose-h1:text-xl prose-h2:text-lg prose-h3:text-base
                      prose-a:text-brand-400 prose-strong:text-white
                      prose-blockquote:border-brand-500 prose-blockquote:text-gray-400">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{

            // ── pre: wrapper for ALL code blocks ───────────────────
            // This is the critical fix: pre must render with
            // white-space:pre so ASCII tree characters are preserved.
            pre({ children }) {
              return (
                <pre
                  style={{
                    backgroundColor: '#0d1117',
                    border: '1px solid #30363d',
                    borderRadius: '8px',
                    padding: '16px',
                    overflowX: 'auto',       // horizontal scroll for wide trees
                    whiteSpace: 'pre',       // KEY: preserves spaces + newlines
                    wordBreak: 'normal',     // prevent line wrapping
                    wordWrap: 'normal',
                    fontSize: '12px',
                    lineHeight: '1.6',
                    fontFamily: 'Consolas, "Courier New", monospace',
                    color: '#e6edf3',
                    margin: '12px 0',
                  }}
                >
                  {children}
                </pre>
              )
            },

            // ── code: inline vs block ──────────────────────────────
            code({ node, inline, className, children, ...props }) {
              const lang = /language-(\w+)/.exec(className || '')?.[1]

              // Block code (inside <pre>) — render plain <code>
              // The <pre> parent above handles all the styling.
              if (!inline) {
                return (
                  <code
                    style={{
                      fontFamily: 'inherit',
                      fontSize: 'inherit',
                      background: 'none',
                      padding: 0,
                      whiteSpace: 'pre',   // also set here as safety net
                    }}
                    {...props}
                  >
                    {lang && (
                      <span style={{
                        position: 'absolute', top: 8, right: 8,
                        fontSize: '10px', color: '#8b949e',
                        background: '#161b22', padding: '1px 6px',
                        borderRadius: '4px',
                      }}>
                        {lang}
                      </span>
                    )}
                    {children}
                  </code>
                )
              }

              // Inline code — small pill style
              return (
                <code
                  style={{
                    backgroundColor: '#1f2937',
                    color: '#93c5fd',
                    padding: '1px 5px',
                    borderRadius: '4px',
                    fontSize: '12px',
                    fontFamily: 'Consolas, monospace',
                  }}
                  {...props}
                >
                  {children}
                </code>
              )
            },

            // ── table ──────────────────────────────────────────────
            table({ children }) {
              return (
                <div style={{ overflowX: 'auto', margin: '16px 0', borderRadius: '6px', border: '1px solid #30363d' }}>
                  <table style={{ minWidth: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                    {children}
                  </table>
                </div>
              )
            },
            th({ children }) {
              return (
                <th style={{
                  backgroundColor: '#161b22', borderBottom: '1px solid #30363d',
                  padding: '8px 12px', textAlign: 'left',
                  fontSize: '11px', fontWeight: 600, color: '#e6edf3',
                }}>
                  {children}
                </th>
              )
            },
            td({ children }) {
              return (
                <td style={{
                  borderBottom: '1px solid #21262d',
                  padding: '7px 12px', fontSize: '12px', color: '#c9d1d9',
                }}>
                  {children}
                </td>
              )
            },
            tr({ children }) {
              return <tr style={{ transition: 'background 0.15s' }}>{children}</tr>
            },
          }}
        >
          {content}
        </ReactMarkdown>
      </div>
    </div>
  )
}