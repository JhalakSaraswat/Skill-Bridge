import { Link } from 'react-router-dom'
import Navbar from '../components/Navbar'
import { Logo } from '../components/Navbar'
import { Target, ShieldCheck, ClipboardCheck, MessageSquare, GraduationCap, Building2, Landmark, Sparkles, ArrowRight } from 'lucide-react'

const FEATURES = [
  { icon: Target, title: 'Explainable skill mapping', text: 'A transparent weighted score shows exactly which skills matter for a role, and why.' },
  { icon: Sparkles, title: 'AI career assistant', text: 'Chat with an assistant that knows your skills, gaps and applications.' },
  { icon: ClipboardCheck, title: 'Verified assessments', text: 'Prove skills with quizzes instead of self-declared claims.' },
  { icon: ShieldCheck, title: 'Privacy by consent', text: 'Choose exactly what companies can see, and when.' },
  { icon: MessageSquare, title: 'Industry feedback loop', text: 'Structured feedback after interviews and internships.' },
  { icon: Landmark, title: 'Faculty analytics', text: 'Anonymized department-level skill-gap insight to shape curricula.' },
]
const AUDIENCES = [
  { icon: GraduationCap, title: 'Students', text: 'Know what to learn for your target role, and track progress against real demand.' },
  { icon: Building2, title: 'Industry', text: 'Find candidates whose skills are validated, not just claimed.' },
  { icon: Landmark, title: 'Institutions', text: 'See where graduates fall short and align training with hiring needs.' },
]
const STEPS = ['Build a skill profile and set privacy preferences', 'Companies post roles with weighted skill requirements', 'SkillBridge scores the match and surfaces gaps', 'Apply, get verified, and close the loop with feedback']

export default function LandingPage() {
  return (
    <div>
      <Navbar />
      <section className="relative overflow-hidden bg-ink-900 text-white">
        <div className="pointer-events-none absolute -left-24 top-0 h-[28rem] w-[28rem] rounded-full bg-brand-600/30 blur-3xl" />
        <div className="pointer-events-none absolute -right-20 bottom-0 h-[26rem] w-[26rem] rounded-full bg-teal-500/20 blur-3xl" />
        <div className="relative mx-auto grid max-w-6xl items-center gap-12 px-6 py-20 lg:grid-cols-2 lg:py-28">
          <div className="fade-up">
            <span className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-3 py-1 text-xs font-semibold text-teal-300">
              <Sparkles className="h-3.5 w-3.5" /> SIH26044 · Academia–Industry collaboration
            </span>
            <h1 className="mt-5 text-4xl font-extrabold leading-[1.1] sm:text-6xl">Bridge Skills.<br /><span className="bg-gradient-to-r from-brand-300 to-teal-300 bg-clip-text text-transparent">Build Careers.</span></h1>
            <p className="mt-5 max-w-lg text-lg text-slate-300">Skill mapping, verified assessments, internships and placements in one portal — with an AI assistant guiding every student.</p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/register" className="btn-primary px-6 py-3 text-base">Get started <ArrowRight className="h-4 w-4" /></Link>
              <Link to="/login" className="inline-flex items-center rounded-xl border border-white/20 px-6 py-3 text-base font-semibold text-white transition hover:bg-white/10">Log in</Link>
            </div>
          </div>
          <div className="fade-up hidden lg:block" aria-hidden="true">
            <div className="rounded-3xl border border-white/10 bg-white/5 p-5 shadow-2xl backdrop-blur">
              <div className="flex items-center justify-between"><p className="text-sm font-bold">Data Analyst Intern</p><span className="rounded-full bg-teal-500/20 px-2.5 py-1 text-xs font-bold text-teal-300">76% match</span></div>
              {[['Python', 4, 4], ['SQL', 2, 4], ['Statistics', 3, 3], ['Power BI', 1, 3]].map(([n, have, need]) => (
                <div key={n} className="mt-4">
                  <div className="flex justify-between text-xs text-slate-300"><span>{n}</span><span>{have}/{need}</span></div>
                  <div className="mt-1.5 h-2 rounded-full bg-white/10"><div className={`h-2 rounded-full ${have >= need ? 'bg-teal-400' : 'bg-amber-400'}`} style={{ width: `${(have / 5) * 100}%` }} /></div>
                </div>
              ))}
              <div className="mt-5 rounded-xl bg-brand-600/30 p-3 text-xs text-brand-100"><Sparkles className="mr-1.5 inline h-3.5 w-3.5" />Focus on SQL joins next — it's your biggest gap for this role.</div>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-6 py-20">
        <h2 className="text-center text-3xl font-extrabold text-ink-900">Everything the ecosystem needs</h2>
        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, text }) => (
            <div key={title} className="card card-hover p-6">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand-50 text-brand-600"><Icon className="h-5 w-5" /></div>
              <h3 className="mt-4 font-bold text-ink-900">{title}</h3>
              <p className="mt-1.5 text-sm text-slate-500">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-white py-20">
        <div className="mx-auto max-w-6xl px-6">
          <h2 className="text-center text-3xl font-extrabold text-ink-900">Built for everyone involved</h2>
          <div className="mt-12 grid gap-5 sm:grid-cols-3">
            {AUDIENCES.map(({ icon: Icon, title, text }) => (
              <div key={title} className="rounded-2xl bg-slate-50 p-7 text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-teal-100 text-teal-700"><Icon className="h-6 w-6" /></div>
                <h3 className="mt-4 text-lg font-bold text-ink-900">{title}</h3>
                <p className="mt-2 text-sm text-slate-500">{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-6 py-20">
        <h2 className="text-center text-3xl font-extrabold text-ink-900">How it works</h2>
        <ol className="mt-12 grid gap-4 sm:grid-cols-2">
          {STEPS.map((s, i) => (
            <li key={s} className="card flex gap-4 p-5">
              <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-teal-500 text-sm font-bold text-white">{i + 1}</span>
              <p className="pt-1.5 text-sm text-slate-600">{s}</p>
            </li>
          ))}
        </ol>
        <div className="mt-12 text-center"><Link to="/register" className="btn-primary px-8 py-3 text-base">Create your free account</Link></div>
      </section>

      <footer className="border-t border-slate-200 bg-white py-8">
        <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-3 px-6 text-sm text-slate-500 sm:flex-row">
          <Logo /><span>Built for Smart India Hackathon (SIH26044)</span>
        </div>
      </footer>
    </div>
  )
}
