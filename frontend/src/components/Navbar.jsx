import { Link, useNavigate } from 'react-router-dom'
import { LogOut, Menu } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { homeForRole } from '../utils/roles'

export function Logo({ light = false }) {
  return (
    <span className="flex items-center gap-2.5">
      <svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true">
        <defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#7a8bfb" /><stop offset="1" stopColor="#14b891" /></linearGradient></defs>
        <rect width="32" height="32" rx="9" fill="url(#lg)" />
        <path d="M6 21c3-8 17-8 20 0" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" fill="none" />
        <path d="M10 21v-4M16 21v-6M22 21v-4" stroke="#fff" strokeWidth="2.2" strokeLinecap="round" />
      </svg>
      <span className={`text-lg font-extrabold tracking-tight ${light ? 'text-white' : 'text-ink-900'}`}>SkillBridge</span>
    </span>
  )
}

export default function Navbar({ onMenuClick }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const initials = user?.full_name?.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase()

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 bg-white/80 backdrop-blur-lg">
      <div className="flex h-16 items-center justify-between px-4 sm:px-6">
        <div className="flex items-center gap-3">
          {user && (
            <button aria-label="Open menu" className="rounded-lg p-2 hover:bg-slate-100 lg:hidden" onClick={onMenuClick}>
              <Menu className="h-5 w-5" />
            </button>
          )}
          <Link to={user ? homeForRole(user.role) : '/'}><Logo /></Link>
        </div>

        {user ? (
          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-semibold leading-tight text-ink-900">{user.full_name}</p>
              <p className="text-xs capitalize text-slate-400">{user.role}</p>
            </div>
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-teal-500 text-xs font-bold text-white">{initials}</div>
            <button onClick={() => { logout(); navigate('/login') }} aria-label="Log out"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-slate-800">
              <LogOut className="h-4.5 w-4.5" />
            </button>
          </div>
        ) : (
          <div className="flex items-center gap-2">
            <Link to="/login" className="btn-secondary">Log in</Link>
            <Link to="/register" className="btn-primary">Get started</Link>
          </div>
        )}
      </div>
    </header>
  )
}
