import { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { Award, BookOpen, Clock3, LayoutDashboard, LogOut, Menu, Moon, Sparkles, Sun, User, X } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import Logo from './Logo'
import { useTheme } from '../hooks/useTheme'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/languages', label: 'Languages', icon: BookOpen },
  { to: '/history', label: 'History', icon: Clock3 },
  { to: '/certificates', label: 'Certificates', icon: Award },
  { to: '/recommendations', label: 'Recommendations', icon: Sparkles },
  { to: '/profile', label: 'Profile', icon: User },
]

export default function Layout({ children }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [theme, toggleTheme] = useTheme()

  const nav = (
    <nav className="flex flex-1 flex-col gap-1 p-3">
      {links.map(({ to, label, icon: Icon }) => (
        <NavLink
          key={to} to={to} onClick={() => setOpen(false)}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
              isActive
                ? 'bg-brand/15 text-brand-ink shadow-[inset_3px_0_0_0_#8B5CF6,0_0_18px_-6px_rgb(139_92_246/0.6)]'
                : 'text-muted hover:bg-brand/10 hover:text-ink'
            }`}
        >
          <Icon size={18} /> {label}
        </NavLink>
      ))}
    </nav>
  )

  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-line bg-sidebar md:flex">
        <div className="p-4"><Logo /></div>
        {nav}
      </aside>

      {open && (
        <div className="fixed inset-0 z-40 md:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setOpen(false)} />
          <aside className="relative flex h-full w-64 flex-col bg-sidebar">
            <div className="flex items-center justify-between p-4">
              <Logo />
              <button aria-label="Close menu" onClick={() => setOpen(false)}><X size={20} /></button>
            </div>
            {nav}
          </aside>
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-line px-4 py-3 bg-sidebar/85 backdrop-blur">
          <button className="md:hidden" aria-label="Open menu" onClick={() => setOpen(true)}><Menu size={22} /></button>
          <div className="hidden text-sm text-muted md:block">Master the Code. Conquer the Challenge.</div>
          <div className="flex items-center gap-2">
            <button className="btn-secondary !px-2.5" aria-label="Toggle theme" onClick={toggleTheme}>
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
            </button>
            <span className="hidden text-sm sm:inline">{user?.full_name}</span>
            <button className="btn-secondary" onClick={() => { logout(); navigate('/') }}>
              <LogOut size={16} /> <span className="hidden sm:inline">Log out</span>
            </button>
          </div>
        </header>
        <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6">{children}</main>
      </div>
    </div>
  )
}
