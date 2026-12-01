import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  User,
  ListChecks,
  ShieldCheck,
  Target,
  Search,
  FileText,
  Sparkles,
  ClipboardCheck,
  MessageSquare,
  Building2,
  PlusCircle,
  Users,
  BarChart3,
  TrendingUp,
  Route,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const NAV = {
  student: [
    {
      to: '/student/dashboard',
      label: 'Dashboard',
      icon: LayoutDashboard,
    },
    {
      to: '/student/profile',
      label: 'Profile',
      icon: User,
    },
    {
      to: '/student/skills',
      label: 'My Skills',
      icon: ListChecks,
    },
    {
      to: '/student/privacy',
      label: 'Privacy Settings',
      icon: ShieldCheck,
    },
    {
      to: '/student/skill-gap',
      label: 'Skill Gap',
      icon: Target,
    },
    {
      to: '/student/roadmap',
      label: 'Personalized Roadmap',
      icon: Route,
    },
    {
      to: '/student/opportunities',
      label: 'Opportunities',
      icon: Search,
    },
    {
      to: '/student/applications',
      label: 'My Applications',
      icon: FileText,
    },
    {
      to: '/student/recommendations',
      label: 'Recommendations',
      icon: Sparkles,
    },
    {
      to: '/student/assessments',
      label: 'Assessments',
      icon: ClipboardCheck,
    },
    {
      to: '/student/feedback',
      label: 'Industry Feedback',
      icon: MessageSquare,
    },
  ],

  company: [
    {
      to: '/company/dashboard',
      label: 'Dashboard',
      icon: LayoutDashboard,
    },
    {
      to: '/company/profile',
      label: 'Company Profile',
      icon: Building2,
    },
    {
      to: '/company/opportunities/new',
      label: 'Create Opportunity',
      icon: PlusCircle,
    },
    {
      to: '/company/opportunities',
      label: 'Manage Opportunities',
      icon: ListChecks,
    },
    {
      to: '/company/applicants',
      label: 'Applicants',
      icon: Users,
    },
  ],

  admin: [
    {
      to: '/admin/dashboard',
      label: 'Dashboard',
      icon: LayoutDashboard,
    },
    {
      to: '/admin/companies',
      label: 'Manage Companies',
      icon: Building2,
    },
    {
      to: '/admin/skills',
      label: 'Manage Skills',
      icon: ListChecks,
    },
    {
      to: '/admin/assessments',
      label: 'Manage Assessments',
      icon: ClipboardCheck,
    },
    {
      to: '/admin/reports',
      label: 'Reports',
      icon: BarChart3,
    },
  ],

  faculty: [
    {
      to: '/faculty/dashboard',
      label: 'Dashboard',
      icon: LayoutDashboard,
    },
    {
      to: '/faculty/skill-trends',
      label: 'Skill Trends',
      icon: TrendingUp,
    },
    {
      to: '/faculty/feedback-analytics',
      label: 'Feedback Analytics',
      icon: MessageSquare,
    },
  ],
}

export default function Sidebar({ open, onClose }) {
  const { user } = useAuth()

  if (!user) {
    return null
  }

  const items = NAV[user.role] || []

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-20 bg-ink-900/50 backdrop-blur-sm lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-30 w-64 -translate-x-full transform bg-ink-900 pt-16 transition-transform lg:sticky lg:top-16 lg:h-[calc(100vh-4rem)] lg:translate-x-0 ${
          open ? 'translate-x-0' : ''
        }`}
      >
        <p className="px-6 pb-2 pt-5 text-[11px] font-bold uppercase tracking-widest text-ink-600">
          {user.role} workspace
        </p>

        <nav className="flex flex-col gap-0.5 px-3 pb-4">
          {items.map(
            ({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end
                onClick={onClose}
                className={({ isActive }) =>
                  `group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? 'bg-white/10 text-white shadow-inner'
                      : 'text-slate-400 hover:bg-white/5 hover:text-white'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <Icon
                      className={`h-4 w-4 ${
                        isActive
                          ? 'text-teal-300'
                          : 'text-slate-500 group-hover:text-slate-300'
                      }`}
                    />

                    {label}
                  </>
                )}
              </NavLink>
            )
          )}
        </nav>
      </aside>
    </>
  )
}