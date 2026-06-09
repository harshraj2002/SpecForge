/**
 * src/hooks/useProjects.js
 * Convenience hook for project CRUD operations.
 * Wraps AppContext dispatch + api calls so components stay thin.
 */
import { useCallback } from 'react'
import { api } from '../api/client'
import { useApp } from '../context/AppContext'

export function useProjects() {
  const { state, dispatch } = useApp()

  const createProject = useCallback(async ({ name, model }) => {
    const project = await api.createProject({ name, model })
    dispatch({ type: 'ADD_PROJECT', payload: project })
    dispatch({ type: 'SET_ACTIVE_PROJECT', payload: project })
    return project
  }, [dispatch])

  const updateProject = useCallback(async (id, data) => {
    const updated = await api.updateProject(id, data)
    dispatch({ type: 'UPDATE_PROJECT', payload: updated })
    return updated
  }, [dispatch])

  const deleteProject = useCallback(async (id) => {
    await api.deleteProject(id)
    dispatch({ type: 'DELETE_PROJECT', payload: id })
  }, [dispatch])

  return {
    projects:       state.projects,
    activeProject:  state.activeProject,
    createProject,
    updateProject,
    deleteProject,
  }
}