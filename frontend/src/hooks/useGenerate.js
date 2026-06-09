/**
 * src/hooks/useGenerate.js
 *
 * FIX 1 — Stale closure on activeProject:
 *   useCallback deps included state.activeProject, but the ref-based buffer
 *   and the activeType local variable inside generateAll could go stale when
 *   the closure captured an old state snapshot. Fixed by reading the project
 *   from a ref that is always current.
 *
 * FIX 2 — generateAll activeType tracking:
 *   The local `activeType` variable is now a ref so it survives re-renders
 *   during the long streaming loop.
 */
import { useState, useCallback, useRef } from 'react'
import { streamArtifact, streamAllArtifacts } from '../api/client'
import { useApp } from '../context/AppContext'

export function useGenerate() {
  const { state, dispatch } = useApp()

  const [isGenerating, setIsGenerating] = useState(false)
  const [currentType,  setCurrentType]  = useState(null)
  const [error,        setError]        = useState(null)

  // Always-current ref to the active project — avoids stale closure issues
  const projectRef  = useRef(state.activeProject)
  projectRef.current = state.activeProject

  // Accumulates streamed tokens per artifact type during a run
  const bufferRef   = useRef({})

  // Tracks which artifact type is currently streaming (ref = survives re-renders)
  const activeTypeRef = useRef('spec')

  // ── Single artifact ─────────────────────────────────────────────────────────

  const generateArtifact = useCallback(async ({ requirement, artifactType }) => {
    const project = projectRef.current
    if (!project) return

    setIsGenerating(true)
    setCurrentType(artifactType)
    setError(null)
    bufferRef.current = { [artifactType]: '' }

    await streamArtifact({
      projectId:    project.id,
      requirement,
      model:        project.model,
      artifactType,
      onToken: (token) => {
        bufferRef.current[artifactType] = (bufferRef.current[artifactType] || '') + token
        dispatch({
          type:    'SET_ARTIFACT',
          payload: {
            projectId: project.id,
            type:      artifactType,
            content:   bufferRef.current[artifactType],
          },
        })
      },
      onDone: () => {
        setIsGenerating(false)
        setCurrentType(null)
      },
      onError: (msg) => {
        setError(msg)
        setIsGenerating(false)
        setCurrentType(null)
      },
    })
  }, [dispatch])

  // ── All artifacts ───────────────────────────────────────────────────────────

  const generateAll = useCallback(async ({ requirement }) => {
    const project = projectRef.current
    if (!project) return

    setIsGenerating(true)
    setCurrentType(null)
    setError(null)
    bufferRef.current   = {}
    activeTypeRef.current = 'spec'

    await streamAllArtifacts({
      projectId: project.id,
      requirement,
      model:     project.model,

      onTypeChange: (type) => {
        activeTypeRef.current = type
        bufferRef.current[type] = ''
        setCurrentType(type)
        // Switch the visible tab to whichever artifact is generating
        dispatch({ type: 'SET_ACTIVE_TAB', payload: type })
      },

      onToken: (token) => {
        const type = activeTypeRef.current
        bufferRef.current[type] = (bufferRef.current[type] || '') + token
        dispatch({
          type:    'SET_ARTIFACT',
          payload: {
            projectId: project.id,
            type,
            content:   bufferRef.current[type],
          },
        })
      },

      onDone: () => {
        setIsGenerating(false)
        setCurrentType(null)
      },

      onError: (msg) => {
        setError(msg)
        setIsGenerating(false)
        setCurrentType(null)
      },
    })
  }, [dispatch])

  return { generateArtifact, generateAll, isGenerating, currentType, error }
}
