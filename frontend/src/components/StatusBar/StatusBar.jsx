/**
 * src/components/StatusBar/StatusBar.jsx
 * Bottom status bar showing Ollama connection + model count.
 * Used in Sidebar — extracted as its own component for reuse.
 */
import { useApp } from '../../context/AppContext'

export default function StatusBar() {
  const { state } = useApp()
  const { ollamaAvailable, availableModels } = state

  const color = ollamaAvailable === null
    ? 'bg-yellow-400'
    : ollamaAvailable
      ? 'bg-green-400'
      : 'bg-red-400'

  const label = ollamaAvailable === null
    ? 'Checking Ollama…'
    : ollamaAvailable
      ? `Ollama ready · ${availableModels.length} model${availableModels.length !== 1 ? 's' : ''}`
      : 'Ollama offline · run ollama serve'

  return (
    <div className="px-4 py-3 border-t border-gray-700">
      <div className="flex items-center gap-2 text-xs">
        <span className={`w-2 h-2 rounded-full shrink-0 ${color}`} />
        <span className="text-gray-400 truncate">{label}</span>
      </div>
    </div>
  )
}