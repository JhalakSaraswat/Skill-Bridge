import { useEffect, useState } from 'react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import { formatDate } from '../../utils/formatters'

const RATING_FIELDS = [
  { key: 'technical_skills_rating', label: 'Technical Skills' },
  { key: 'communication_rating', label: 'Communication' },
  { key: 'problem_solving_rating', label: 'Problem Solving' },
  { key: 'teamwork_rating', label: 'Teamwork' },
  { key: 'professionalism_rating', label: 'Professionalism' },
]

export default function IndustryFeedbackPage() {
  const [feedback, setFeedback] = useState(null)

  useEffect(() => {
    api.get('/students/me/feedback').then(res => setFeedback(res.data))
  }, [])

  if (!feedback) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Industry Feedback</h1>
        <p className="page-sub">Feedback shared by companies after your interviews and internships.</p>
      </div>

      {feedback.length === 0 ? (
        <EmptyState title="No feedback yet" description="Feedback will appear here once a company shares it after your interview or internship." />
      ) : (
        <div className="space-y-4">
          {feedback.map(f => (
            <div key={f.id} className="card p-6">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-gray-900">{f.company_name}</p>
                  <p className="text-xs text-gray-500">{f.opportunity_title} · {formatDate(f.created_at)}</p>
                </div>
                <span className="badge bg-brand-50 text-brand-700 capitalize">{f.feedback_stage.replace('_', ' ')}</span>
              </div>
              <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
                {RATING_FIELDS.map(rf => (
                  <div key={rf.key} className="rounded-lg bg-gray-50 p-3 text-center">
                    <p className="text-lg font-bold text-brand-600">{f[rf.key]}/5</p>
                    <p className="text-[11px] text-gray-500">{rf.label}</p>
                  </div>
                ))}
              </div>
              {f.strengths && <p className="mt-4 text-sm"><span className="font-semibold text-gray-700">Strengths: </span>{f.strengths}</p>}
              {f.improvement_areas && <p className="mt-1 text-sm"><span className="font-semibold text-gray-700">Areas to improve: </span>{f.improvement_areas}</p>}
              {f.recommended_skills && <p className="mt-1 text-sm"><span className="font-semibold text-gray-700">Recommended skills: </span>{f.recommended_skills}</p>}
              {f.comments && <p className="mt-2 text-sm italic text-gray-500">"{f.comments}"</p>}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
