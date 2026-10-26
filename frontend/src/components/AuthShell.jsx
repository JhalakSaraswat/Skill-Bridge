
import { Link } from 'react-router-dom'
import { Logo } from './Navbar'
import { Target, ShieldCheck, Sparkles } from 'lucide-react'

export default function AuthShell({ title, subtitle, children, footer }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      {/* Left branding panel */}
      <aside className="relative hidden overflow-hidden bg-ink-900 p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-brand-600/30 blur-3xl" />

        <div className="pointer-events-none absolute -bottom-32 -left-16 h-96 w-96 rounded-full bg-teal-500/20 blur-3xl" />

        <Link to="/" className="relative">
          <Logo light />
        </Link>

        <div className="relative space-y-8">
          <h2 className="text-4xl font-extrabold leading-tight">
            Bridge Skills.
            <br />
            <span className="text-teal-300">Build Careers.</span>
          </h2>

          <ul className="space-y-4 text-sm text-slate-300">
            {[
              [Target, 'Explainable skill-match scores for every role'],
              [Sparkles, 'AI career assistant that knows your skill gaps'],
              [ShieldCheck, 'You control exactly who sees your profile'],
            ].map(([Icon, text]) => (
              <li key={text} className="flex items-center gap-3">
                <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/10">
                  <Icon className="h-4 w-4 text-teal-300" />
                </span>
                {text}
              </li>
            ))}
          </ul>
        </div>

        {/* SIH footer removed */}
      </aside>

      {/* Login / registration panel */}
      <main className="flex items-center justify-center px-4 py-10">
        <div className="w-full max-w-md fade-up">
          <Link to="/" className="mb-8 block lg:hidden">
            <Logo />
          </Link>

          <h1 className="page-title">{title}</h1>
          <p className="page-sub mb-6">{subtitle}</p>

          {children}

          {footer && (
            <p className="mt-6 text-center text-sm text-slate-500">
              {footer}
            </p>
          )}
        </div>
      </main>
    </div>
  )
}