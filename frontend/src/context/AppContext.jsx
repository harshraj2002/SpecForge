/**
 * src/context/AppContext.jsx
 * Global application state.
 *
 * FIX: ollamaAvailable=null no longer blocks the Generate button.
 *      The button is only disabled when explicitly false.
 */
import { createContext, useContext, useReducer, useEffect } from 'react'
import { api } from '../api/client'

const AppContext = createContext(null)

const initialState = {
  projects:        [],
  activeProject:   null,
  activeTab:       'spec',
  artifacts:       {},      // { [projectId]: { spec: "...", api: "..." } }
  ollamaAvailable: null,    // null=checking, true=ok, false=down
  availableModels: [],
  error:           null,
}

function reducer(state, action) {
  switch (action.type) {
    case 'SET_PROJECTS':
      return { ...state, projects: action.payload }

    case 'ADD_PROJECT':
      return { ...state, projects: [action.payload, ...state.projects] }

    case 'UPDATE_PROJECT':
      return {
        ...state,
        projects:      state.projects.map(p => p.id === action.payload.id ? action.payload : p),
        activeProject: state.activeProject?.id === action.payload.id ? action.payload : state.activeProject,
      }

    case 'DELETE_PROJECT':
      return {
        ...state,
        projects:      state.projects.filter(p => p.id !== action.payload),
        activeProject: state.activeProject?.id === action.payload ? null : state.activeProject,
      }

    case 'SET_ACTIVE_PROJECT':
      return { ...state, activeProject: action.payload, activeTab: 'spec' }

    case 'SET_ACTIVE_TAB':
      return { ...state, activeTab: action.payload }

    case 'SET_ARTIFACT': {
      const { projectId, type, content } = action.payload
      return {
        ...state,
        artifacts: {
          ...state.artifacts,
          [projectId]: {
            ...(state.artifacts[projectId] || {}),
            [type]: content,
          },
        },
      }
    }

    case 'SET_ARTIFACTS': {
      const { projectId, artifacts } = action.payload
      return {
        ...state,
        artifacts: { ...state.artifacts, [projectId]: artifacts },
      }
    }

    case 'SET_OLLAMA':
      return { ...state, ollamaAvailable: action.payload }

    case 'SET_MODELS':
      return { ...state, availableModels: action.payload }

    case 'SET_ERROR':
      return { ...state, error: action.payload }

    default:
      return state
  }
}

export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState)

  // On mount: load projects + check Ollama
  useEffect(() => {
    api.listProjects()
      .then(projects => dispatch({ type: 'SET_PROJECTS', payload: projects }))
      .catch(() => {})

    api.listModels()
      .then(({ models, available }) => {
        dispatch({ type: 'SET_OLLAMA', payload: available })
        dispatch({ type: 'SET_MODELS', payload: models || [] })
      })
      .catch(() => dispatch({ type: 'SET_OLLAMA', payload: false }))
  }, [])

  // Load artifacts whenever the active project changes
  useEffect(() => {
    if (!state.activeProject) return
    const pid = state.activeProject.id
    api.listArtifacts(pid)
      .then(artifacts => {
        const map = {}
        artifacts.forEach(a => { map[a.type] = a.content })
        dispatch({ type: 'SET_ARTIFACTS', payload: { projectId: pid, artifacts: map } })
      })
      .catch(() => {})
  }, [state.activeProject?.id])

  return (
    <AppContext.Provider value={{ state, dispatch }}>
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useApp must be used inside AppProvider')
  return ctx
}
