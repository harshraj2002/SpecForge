/**
 * src/components/ModelSelector/ModelSelector.jsx
 *
 * Dropdown to change the Ollama model for the active project.
 * Shows all models returned by GET /api/generate/models.
 * On change: calls PUT /api/projects/{id} and updates global state.
 */
import { useState } from 'react'
import { ChevronDown, CheckCircle2, Loader2 } from 'lucide-react'
import { useApp } from '../../context/AppContext'
import { api } from '../../api/client'

export default function ModelSelector() {
  const { state, dispatch } = useApp()
  const [saving, setSaving] = useState(false)
  const [open,   setOpen]   = useState(false)

  const project  = state.activeProject
  const models   = state.availableModels

  if (!project) return null

  // Fallback list if Ollama models haven't loaded yet
  const modelList = models.length > 0
    ? models
    : ['qwen2.5-coder:7b', 'deepseek-coder:6.7b', 'llama3.2:3b', 'mistral:7b']

  async function handleSelect(model) {
    if (model === project.model || saving) return
    setOpen(false)
    setSaving(true)
    try {
      const updated = await api.updateProject(project.id, { model })
      dispatch({ type: 'UPDATE_PROJECT', payload: updated })
    } catch (err) {
      console.error('Failed to update model:', err)
    }
    setSaving(false)
  }

  return (
    <div className="relative">
      {/* Trigger button */}
      <button
        onClick={() => setOpen(v => !v)}
        disabled={saving}
        className="flex items-center gap-1.5 text-xs bg-gray-800 hover:bg-gray-700
                   border border-gray-700 hover:border-gray-500
                   text-gray-300 hover:text-white px-2.5 py-1.5 rounded-lg
                   transition-colors disabled:opacity-50"
        title="Change AI model"
      >
        {saving
          ? <Loader2 size={12} className="animate-spin text-brand-400" />
          : <span className="w-2 h-2 bg-brand-400 rounded-full" />
        }
        <span className="font-mono max-w-[140px] truncate">{project.model}</span>
        <ChevronDown size={12} className={`transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>

      {/* Dropdown */}
      {open && (
        <>
          {/* Click-outside overlay */}
          <div
            className="fixed inset-0 z-10"
            onClick={() => setOpen(false)}
          />
          <div className="absolute right-0 top-full mt-1 z-20 min-w-[220px]
                          bg-gray-800 border border-gray-700 rounded-lg shadow-xl
                          overflow-hidden">
            <div className="px-3 py-1.5 border-b border-gray-700">
              <p className="text-xs text-gray-400 font-medium">Select Ollama Model</p>
            </div>
            <div className="py-1 max-h-60 overflow-y-auto">
              {modelList.map(model => (
                <button
                  key={model}
                  onClick={() => handleSelect(model)}
                  className={`w-full flex items-center justify-between px-3 py-2 text-xs
                              text-left transition-colors
                              ${model === project.model
                                ? 'bg-brand-600/30 text-brand-300'
                                : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                              }`}
                >
                  <span className="font-mono">{model}</span>
                  {model === project.model && (
                    <CheckCircle2 size={13} className="text-brand-400 shrink-0" />
                  )}
                </button>
              ))}
            </div>
            {models.length === 0 && (
              <div className="px-3 py-2 border-t border-gray-700">
                <p className="text-xs text-gray-500">
                  Run <code className="bg-gray-900 px-1 rounded">ollama pull &lt;model&gt;</code> to add models
                </p>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}