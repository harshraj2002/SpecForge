/**
 * src/App.jsx
 * Root component — wraps everything in AppProvider and renders the two-panel layout.
 */
import { AppProvider } from './context/AppContext'
import Sidebar from './components/Sidebar/Sidebar'
import WorkspacePage from './pages/WorkspacePage'

export default function App() {
  return (
    <AppProvider>
      <div className="flex h-screen bg-gray-950 text-white overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex flex-col overflow-hidden">
          <WorkspacePage />
        </main>
      </div>
    </AppProvider>
  )
}
