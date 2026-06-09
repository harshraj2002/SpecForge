/**
 * src/components/Sidebar/Sidebar.jsx
 * Left sidebar: project list, new project form (with model picker), Ollama status.
 * Uses useProjects hook and the extracted StatusBar component.
 */
import { useState } from 'react'
import { Plus, Trash2, FolderOpen, Zap } from 'lucide-react'
import { useApp } from '../../context/AppContext'
import { useProjects } from '../../hooks/useProjects'
import StatusBar from '../StatusBar/StatusBar'

export default function Sidebar() {
  const { state, dispatch } = useApp()
  const { createProject, deleteProject } = useProjects()

  const [showNew,   setShowNew]   = useState(false)
  const [newName,   setNewName]   = useState('')
  const [newModel,  setNewModel]  = useState('')
  const [creating,  setCreating]  = useState(false)
  const [error,     setError]     = useState('')

  // Default model: first available from Ollama, or fallback
  const defaultModel = state.availableModels[0] || 'qwen2.5-coder:7b'
  const modelList    = state.availableModels.length > 0
    ? state.availableModels
    : ['qwen2.5-coder:7b', 'deepseek-coder:6.7b', 'llama3.2:3b', 'mistral:7b']

  function handleShowNew() {
    setNewName('')
    setNewModel(defaultModel)
    setError('')
    setShowNew(true)
  }

  async function handleCreate(e) {
    e.preventDefault()
    if (!newName.trim()) { setError('Name is required'); return }
    setCreating(true)
    setError('')
    try {
      await createProject({ name: newName.trim(), model: newModel || defaultModel })
      setShowNew(false)
      setNewName('')
      setNewModel('')
    } catch (err) {
      setError(err.message || 'Failed to create project')
    }
    setCreating(false)
  }

  async function handleDelete(e, id) {
    e.stopPropagation()
    if (!confirm('Delete this project and all its generated artifacts?')) return
    try {
      await deleteProject(id)
    } catch (err) {
      alert('Failed to delete: ' + err.message)
    }
  }

  return (
    <aside className="w-64 bg-gray-900 text-gray-100 flex flex-col h-full border-r border-gray-700">

      {/* ── Logo ────────────────────────────────────────────────────────── */}
      <div className="px-4 py-4 border-b border-gray-700">
        <div className="flex items-center gap-2">
          <Zap className="text-brand-400" size={22} />
          <span className="font-bold text-lg tracking-tight">SpecForge</span>
        </div>
        <p className="text-xs text-gray-400 mt-0.5">AI Spec Generator</p>
      </div>

      {/* ── New Project ─────────────────────────────────────────────────── */}
      <div className="px-3 py-3 border-b border-gray-700">
        {showNew ? (
          <form onSubmit={handleCreate} className="space-y-2">
            {/* Project name */}
            <input
              autoFocus
              value={newName}
              onChange={e => setNewName(e.target.value)}
              placeholder="Project name…"
              className="w-full text-sm bg-gray-800 border border-gray-600 rounded px-2 py-1.5
                         text-white placeholder-gray-500 focus:outline-none focus:border-brand-400"
            />

            {/* Model selector */}
            <select
              value={newModel || defaultModel}
              onChange={e => setNewModel(e.target.value)}
              className="w-full text-xs bg-gray-800 border border-gray-600 rounded px-2 py-1.5
                         text-gray-200 focus:outline-none focus:border-brand-400"
            >
              {modelList.map(m => (
                <option key={m} value={m}>{m}</option>
              ))}
            </select>

            {error && (
              <p className="text-xs text-red-400">{error}</p>
            )}

            {/* Buttons */}
            <div className="flex gap-2">
              <button
                type="submit"
                disabled={creating}
                className="flex-1 text-xs bg-brand-500 hover:bg-brand-600
                           disabled:opacity-50 px-2 py-1.5 rounded text-white
                           transition-colors font-medium"
              >
                {creating ? 'Creating…' : 'Create Project'}
              </button>
              <button
                type="button"
                onClick={() => setShowNew(false)}
                className="text-xs text-gray-400 hover:text-white px-2 py-1.5 rounded
                           hover:bg-gray-800 transition-colors"
              >
                Cancel
              </button>
            </div>
          </form>
        ) : (
          <button
            onClick={handleShowNew}
            className="w-full flex items-center gap-2 text-sm text-gray-300 hover:text-white
                       hover:bg-gray-800 px-2 py-2 rounded transition-colors"
          >
            <Plus size={16} /> New Project
          </button>
        )}
      </div>

      {/* ── Project list ────────────────────────────────────────────────── */}
      <nav className="flex-1 overflow-y-auto py-2">
        {state.projects.length === 0 && (
          <p className="text-xs text-gray-500 px-4 py-6 text-center leading-relaxed">
            No projects yet.<br />Click "New Project" to get started.
          </p>
        )}
        {state.projects.map(project => {
          const isActive = state.activeProject?.id === project.id
          return (
            <div
              key={project.id}
              className={`group flex items-center justify-between px-3 py-2.5
                          cursor-pointer transition-colors
                          ${isActive
                            ? 'bg-brand-600 text-white'
                            : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                          }`}
              onClick={() => dispatch({ type: 'SET_ACTIVE_PROJECT', payload: project })}
            >
              <span className="flex items-center gap-2 min-w-0">
                <FolderOpen size={14} className="shrink-0" />
                <span className="truncate text-sm">{project.name}</span>
              </span>
              <button
                onClick={e => handleDelete(e, project.id)}
                className={`shrink-0 p-0.5 ml-1 rounded transition-colors
                            opacity-0 group-hover:opacity-100
                            hover:text-red-400
                            ${isActive ? 'text-blue-200' : 'text-gray-500'}`}
                title="Delete project"
              >
                <Trash2 size={13} />
              </button>
            </div>
          )
        })}
      </nav>

      {/* ── Ollama status ────────────────────────────────────────────────── */}
      <StatusBar />
    </aside>
  )
}