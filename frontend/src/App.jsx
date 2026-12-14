import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Languages from './pages/Languages'
import Curriculum from './pages/Curriculum'
import Lesson from './pages/Lesson'
import Profile from './pages/Profile'
import DashboardPanel from './pages/DashboardPanel'

function Protected({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="p-10 text-center text-muted">Loading…</div>
  if (!user) return <Navigate to="/login" replace />
  return <Layout>{children}</Layout>
}

function GuestOnly({ children }) {
  const { user, loading } = useAuth()
  if (loading) return null
  return user ? <Navigate to="/dashboard" replace /> : children
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<GuestOnly><Login /></GuestOnly>} />
      <Route path="/register" element={<GuestOnly><Register /></GuestOnly>} />
      <Route path="/dashboard" element={<Protected><Dashboard /></Protected>} />
      <Route path="/history" element={<Protected><DashboardPanel /></Protected>} />
      <Route path="/certificates" element={<Protected><DashboardPanel /></Protected>} />
      <Route path="/recommendations" element={<Protected><DashboardPanel /></Protected>} />
      <Route path="/languages" element={<Protected><Languages /></Protected>} />
      <Route path="/languages/:languageId" element={<Protected><Curriculum /></Protected>} />
      <Route path="/lessons/:lessonId" element={<Protected><Lesson /></Protected>} />
      <Route path="/profile" element={<Protected><Profile /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
