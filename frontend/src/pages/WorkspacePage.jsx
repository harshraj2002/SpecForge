/**
 * src/pages/WorkspacePage.jsx
 *
 * FIX — Generate button disabled logic:
 *   Was: disabled when ollamaAvailable === null (still checking).
 *   Now: only disabled when ollamaAvailable === false (confirmed down).
 *   null means "still checking" — allow the user to try.
 */
import { useState } from 'react'
import {
  Wand2, FileText, Database, Globe, FolderTree,
  Code2, TestTube2, MessageSquare, BookOpen, Download,
  ChevronDown, Loader2, AlertCircle, RefreshCw,
} from 'lucide-react'
import { useApp } from '../context/AppContext'
import { useGenerate } from '../hooks/useGenerate'
import { api } from '../api/client'
import MarkdownViewer from '../components/MarkdownViewer/MarkdownViewer'
import ChatView from '../components/ChatView/ChatView'
import ModelSelector from '../components/ModelSelector/ModelSelector'

const TABS = [
  { id: 'spec',         label: 'Spec',         icon: FileText  },
  { id: 'architecture', label: 'Architecture',  icon: BookOpen  },
  { id: 'schema',       label: 'DB Schema',     icon: Database  },
  { id: 'api',          label: 'REST API',      icon: Globe     },
  { id: 'folders',      label: 'Folders',       icon: FolderTree},
  { id: 'backend',      label: 'Backend',       icon: Code2     },
  { id: 'frontend',     label: 'Frontend',      icon: Code2     },
  { id: 'tests',        label: 'Tests',         icon: TestTube2 },
  { id: 'readme',       label: 'README',        icon: FileText  },
  { id: 'chat',         label: 'Chat',          icon: MessageSquare },
]

export default function WorkspacePage() {
  const { state, dispatch } = useApp()
  const { generateArtifact, generateAll, isGenerating, currentType, error } = useGenerate()

  const [requirement, setRequirement] = useState('')
  const [showInput,   setShowInput]   = useState(true)

  const project   = state.activeProject
  const activeTab = state.activeTab
  const artifacts = state.artifacts[project?.id] || {}

  // ── No project selected ────────────────────────────────────────────────────
  if (!project) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-950 text-gray-400">
        <div className="text-center space-y-3">
          <Wand2 size={52} className="mx-auto opacity-20" />
          <p className="text-lg font-semibold text-gray-300">Select or create a project</p>
          <p className="text-sm text-gray-500">Use the sidebar to get started.</p>
        </div>
      </div>
    )
  }

  // ── Handlers ────────────────────────────────────────────────────────────────
  async function handleGenerateAll() {
    if (!requirement.trim() || isGenerating) return
    setShowInput(false)
    await generateAll({ requirement })
  }

  async function handleGenerateTab() {
    if (!requirement.trim() || isGenerating || activeTab === 'chat') return
    await generateArtifact({ requirement, artifactType: activeTab })
  }

  // The generate button is disabled ONLY when Ollama is confirmed down (false),
  // not when it's still checking (null).
  const ollamaDown     = state.ollamaAvailable === false
  const generateDisabled = isGenerating || !requirement.trim() || ollamaDown

  return (
    <div className="flex flex-col h-full bg-gray-950 overflow-hidden">

      {/* ── Project header ──────────────────────────────────────────────── */}
      <header className="flex items-center justify-between px-5 py-3 border-b border-gray-800 bg-gray-900 shrink-0">
        <div>
          <h1 className="font-semibold text-white leading-tight">{project.name}</h1>
          <p className="text-xs text-gray-400 mt-0.5">Change model below ↘</p>
        </div>
        <div className="flex items-center gap-2">
          {/* Live model switcher — saves to DB on change */}
          <ModelSelector />
          <a
            href={api.exportMarkdown(project.id)}
            target="_blank" rel="noreferrer"
            className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white
                       bg-gray-800 hover:bg-gray-700 px-3 py-1.5 rounded transition-colors"
          >
            <Download size={13} /> .md
          </a>
          <a
            href={api.exportZip(project.id)}
            target="_blank" rel="noreferrer"
            className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white
                       bg-gray-800 hover:bg-gray-700 px-3 py-1.5 rounded transition-colors"
          >
            <Download size={13} /> .zip
          </a>
        </div>
      </header>

      {/* ── Requirement input panel ─────────────────────────────────────── */}
      <div className="border-b border-gray-800 bg-gray-900/60 shrink-0">
        {/* Toggle row */}
        <button
          onClick={() => setShowInput(v => !v)}
          className="w-full flex items-center justify-between px-5 py-2.5 text-sm
                     text-gray-300 hover:text-white transition-colors"
        >
          <span className="flex items-center gap-2 font-medium">
            <Wand2 size={15} className="text-brand-400" />
            Project Requirement
          </span>
          <ChevronDown
            size={15}
            className={`transition-transform duration-200 ${showInput ? 'rotate-0' : '-rotate-90'}`}
          />
        </button>

        {showInput && (
          <div className="px-5 pb-4 space-y-3">
            <textarea
              value={requirement}
              onChange={e => setRequirement(e.target.value)}
              placeholder={
                'Describe your project in plain English…\n' +
                'e.g. A task management app where teams can create projects, ' +
                'assign tasks with due dates, track progress with kanban boards, ' +
                'and get email notifications.'
              }
              rows={4}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg
                         px-3 py-2.5 text-sm text-white placeholder-gray-500
                         resize-none focus:outline-none focus:border-brand-400
                         leading-relaxed transition-colors"
            />

            {/* Error banner */}
            {error && (
              <div className="flex items-start gap-2 bg-red-900/30 border border-red-700
                              text-red-300 text-xs px-3 py-2.5 rounded">
                <AlertCircle size={14} className="mt-0.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {/* Ollama-down warning */}
            {ollamaDown && (
              <div className="flex items-center gap-2 bg-yellow-900/20 border border-yellow-700/50
                              text-yellow-300 text-xs px-3 py-2 rounded">
                <AlertCircle size={13} />
                Ollama is offline — run <code className="font-mono bg-black/30 px-1 rounded">ollama serve</code>
                , then refresh.
              </div>
            )}

            {/* Action buttons */}
            <div className="flex flex-wrap gap-2 items-center">
              {/* Generate All */}
              <button
                onClick={handleGenerateAll}
                disabled={generateDisabled}
                className="flex items-center gap-2 bg-brand-500 hover:bg-brand-600
                           disabled:opacity-40 disabled:cursor-not-allowed
                           text-white text-sm px-4 py-2 rounded-lg font-medium
                           transition-colors"
              >
                {isGenerating && !currentType ? (
                  <><Loader2 size={14} className="animate-spin" /> Starting…</>
                ) : isGenerating ? (
                  <><Loader2 size={14} className="animate-spin" /> Generating ({currentType})…</>
                ) : (
                  <><Wand2 size={14} /> Generate All Artifacts</>
                )}
              </button>

              {/* Generate current tab only (not visible in chat tab) */}
              {activeTab !== 'chat' && !isGenerating && (
                <button
                  onClick={handleGenerateTab}
                  disabled={generateDisabled}
                  className="flex items-center gap-2 text-sm text-brand-300 hover:text-white
                             border border-brand-600/60 hover:border-brand-400
                             disabled:opacity-40 disabled:cursor-not-allowed
                             px-3 py-2 rounded-lg transition-colors"
                >
                  <RefreshCw size={13} />
                  Regenerate {TABS.find(t => t.id === activeTab)?.label}
                </button>
              )}
            </div>
          </div>
        )}
      </div>

      {/* ── Tab bar ─────────────────────────────────────────────────────── */}
      <div className="flex overflow-x-auto border-b border-gray-800 bg-gray-900 shrink-0
                      scrollbar-thin scrollbar-track-gray-900 scrollbar-thumb-gray-700">
        {TABS.map(tab => {
          const Icon       = tab.icon
          const hasContent = tab.id !== 'chat' && !!artifacts[tab.id]
          const isActive   = activeTab === tab.id
          const isStreaming = currentType === tab.id

          return (
            <button
              key={tab.id}
              onClick={() => dispatch({ type: 'SET_ACTIVE_TAB', payload: tab.id })}
              className={`
                flex items-center gap-1.5 px-4 py-2.5 text-xs font-medium
                whitespace-nowrap border-b-2 transition-colors shrink-0 select-none
                ${isActive
                  ? 'border-brand-400 text-brand-300 bg-gray-800'
                  : 'border-transparent text-gray-400 hover:text-gray-200 hover:bg-gray-800/60'
                }
              `}
            >
              <Icon size={13} />
              {tab.label}
              {hasContent && !isStreaming && (
                <span className="w-1.5 h-1.5 bg-green-400 rounded-full" title="Content generated" />
              )}
              {isStreaming && (
                <Loader2 size={11} className="animate-spin text-brand-400" />
              )}
            </button>
          )
        })}
      </div>

      {/* ── Content area ────────────────────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto">
        {activeTab === 'chat' ? (
          <ChatView />
        ) : (
          <MarkdownViewer
            content={artifacts[activeTab]}
            className="min-h-full"
            onClear={artifacts[activeTab] ? async () => {
              await api.deleteArtifact(project.id, activeTab)
              dispatch({ type: 'SET_ARTIFACT', payload: { projectId: project.id, type: activeTab, content: '' } })
            } : undefined}
          />
        )}
      </div>

    </div>
  )
}