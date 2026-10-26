import { Link } from 'react-router-dom'
import { MapPin, Briefcase, Clock } from 'lucide-react'
import StatusBadge from './StatusBadge'
import MatchScoreCard from './MatchScoreCard'
import { formatDate } from '../utils/formatters'

export default function OpportunityCard({ opportunity }) {
  const o = opportunity
  return (
    <Link to={`/student/opportunities/${o.id}`} className="card block p-5 transition hover:border-brand-300 hover:shadow-md">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-base font-semibold text-gray-900">{o.title}</h3>
          <p className="text-sm text-gray-500">{o.company_name}</p>
        </div>
        {o.match_score !== null && o.match_score !== undefined && (
          <MatchScoreCard score={o.match_score} category={o.match_score >= 75 ? 'strong' : o.match_score >= 50 ? 'moderate' : 'low'} />
        )}
      </div>
      <div className="mt-4 flex flex-wrap gap-3 text-xs text-gray-500">
        <span className="inline-flex items-center gap-1"><MapPin className="h-3.5 w-3.5" />{o.location || 'Not specified'}</span>
        <span className="inline-flex items-center gap-1"><Briefcase className="h-3.5 w-3.5" />{o.opportunity_type === 'full_time' ? 'Full-time' : 'Internship'} · {o.work_mode}</span>
        <span className="inline-flex items-center gap-1"><Clock className="h-3.5 w-3.5" />Deadline {formatDate(o.deadline)}</span>
      </div>
      <div className="mt-4 flex flex-wrap gap-2">
        {(o.required_skills || []).slice(0, 4).map(s => (
          <span key={s.id} className="rounded-full bg-gray-100 px-2.5 py-1 text-xs text-gray-600">{s.skill_name}</span>
        ))}
      </div>
    </Link>
  )
}
