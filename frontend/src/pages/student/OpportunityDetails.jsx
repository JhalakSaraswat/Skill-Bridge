import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { MapPin, Briefcase, Clock, Users } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import MatchScoreCard from '../../components/MatchScoreCard'
import { formatDate } from '../../utils/formatters'

export default function OpportunityDetails() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [opportunity, setOpportunity] = useState(null)
  const [match, setMatch] = useState(null)
  const [coverLetter, setCoverLetter] = useState('')
  const [applying, setApplying] = useState(false)
  const [applied, setApplied] = useState(false)

  useEffect(() => {
    api.get(`/opportunities/${id}`).then(res => setOpportunity(res.data))
    api.get(`/opportunities/${id}/match`).then(res => setMatch(res.data)).catch(() => {})
  }, [id])

  const apply = async () => {
    setApplying(true)
    try {
      await api.post(`/opportunities/${id}/apply`, { cover_letter: coverLetter })
      toast.success('Application submitted!')
      setApplied(true)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not apply.')
    } finally {
      setApplying(false)
    }
  }

  if (!opportunity) return <LoadingSpinner />

  const deadlinePassed = opportunity.deadline && new Date(opportunity.deadline) < new Date()

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="card p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="page-title">{opportunity.title}</h1>
            <p className="page-sub">{opportunity.company_name}</p>
          </div>
          {match && <MatchScoreCard score={match.match_score} category={match.match_category} />}
        </div>
        <div className="mt-4 flex flex-wrap gap-4 text-sm text-gray-500">
          <span className="inline-flex items-center gap-1.5"><MapPin className="h-4 w-4" />{opportunity.location}</span>
          <span className="inline-flex items-center gap-1.5"><Briefcase className="h-4 w-4" />{opportunity.opportunity_type === 'full_time' ? 'Full-time' : 'Internship'} · {opportunity.work_mode}</span>
          <span className="inline-flex items-center gap-1.5"><Clock className="h-4 w-4" />Deadline {formatDate(opportunity.deadline)}</span>
          <span className="inline-flex items-center gap-1.5"><Users className="h-4 w-4" />{opportunity.openings} opening(s)</span>
        </div>
        <p className="mt-4 text-sm text-gray-700">{opportunity.description}</p>
        {opportunity.stipend_or_salary && <p className="mt-2 text-sm font-medium text-gray-800">Compensation: {opportunity.stipend_or_salary}</p>}
      </div>

      <div className="card p-6">
        <h2 className="text-sm font-semibold text-gray-800">Required skills</h2>
        <div className="mt-4 overflow-hidden rounded-xl border border-gray-200">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-left text-xs uppercase text-gray-500">
              <tr>
                <th className="px-4 py-2">Skill</th>
                <th className="px-4 py-2">Required level</th>
                <th className="px-4 py-2">Importance</th>
                <th className="px-4 py-2">Mandatory</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {opportunity.required_skills.map(s => (
                <tr key={s.id}>
                  <td className="px-4 py-2 font-medium text-gray-800">{s.skill_name}</td>
                  <td className="px-4 py-2">{s.required_level}/5</td>
                  <td className="px-4 py-2">{s.importance_weight}/5</td>
                  <td className="px-4 py-2">{s.is_mandatory ? 'Yes' : 'No'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {match && (
        <div className="card p-6">
          <h2 className="text-sm font-semibold text-gray-800">Match & eligibility analysis</h2>
          <div className={`mt-3 rounded-xl p-4 text-sm ${match.eligibility_status === 'eligible' ? 'bg-emerald-50 text-emerald-800' : 'bg-amber-50 text-amber-800'}`}>
            <p className="font-semibold">{match.eligibility_status === 'eligible' ? 'You are eligible to apply.' : 'Not currently eligible'}</p>
            <ul className="mt-1 list-inside list-disc space-y-0.5">
              {match.eligibility_reasons.map((r, i) => <li key={i}>{r}</li>)}
            </ul>
          </div>
          <p className="mt-3 text-sm text-gray-600">{match.skill_gap_summary}</p>

          <SkillList title="Matched skills" items={match.matched_skills} color="text-emerald-700" />
          <SkillList title="Partially matched" items={match.partially_matched_skills} color="text-amber-700" />
          <SkillList title="Missing skills" items={match.missing_skills} color="text-red-700" />
        </div>
      )}

      <div className="card p-6">
        <h2 className="text-sm font-semibold text-gray-800">Apply</h2>
        {applied ? (
          <p className="mt-3 text-sm text-emerald-700">Application submitted successfully!</p>
        ) : deadlinePassed || opportunity.status !== 'active' ? (
          <p className="mt-3 text-sm text-gray-500">This opportunity is no longer accepting applications.</p>
        ) : (
          <div className="mt-3 space-y-3">
            <textarea
              className="input-field" rows={3} placeholder="Add a short cover note (optional)"
              value={coverLetter} onChange={e => setCoverLetter(e.target.value)}
            />
            <div className="flex gap-3">
              <button className="btn-primary" disabled={applying} onClick={apply}>{applying ? 'Submitting…' : 'Apply now'}</button>
              <button className="btn-secondary" onClick={() => navigate(-1)}>Back</button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function SkillList({ title, items, color }) {
  if (!items || items.length === 0) return null
  return (
    <div className="mt-4">
      <p className={`text-xs font-semibold ${color}`}>{title}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        {items.map(s => (
          <span key={s.skill_id} className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-700">
            {s.skill_name} — you: {s.student_level}, required: {s.required_level}
          </span>
        ))}
      </div>
    </div>
  )
}
