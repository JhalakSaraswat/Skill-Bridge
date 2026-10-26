import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Clock, BarChart3 } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AssessmentsPage() {
  const [assessments, setAssessments] = useState(null)
  const [history, setHistory] = useState([])
  const navigate = useNavigate()

  useEffect(() => {
    api.get('/assessments').then(res => setAssessments(res.data))
    api.get('/assessments/me/attempts').then(res => setHistory(res.data))
  }, [])

  if (!assessments) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Assessments</h1>
        <p className="page-sub">Verify your skills beyond self-declaration with a short timed quiz.</p>
      </div>

      <div className="grid gap-5 sm:grid-cols-2">
        {assessments.map(a => (
          <div key={a.id} className="card p-5">
            <h3 className="text-base font-semibold text-gray-900">{a.title}</h3>
            <p className="mt-1 text-sm text-gray-500">{a.description}</p>
            <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
              <span className="inline-flex items-center gap-1"><Clock className="h-3.5 w-3.5" />{a.duration_minutes} min</span>
              <span>{a.total_questions} questions</span>
              <span className="capitalize">{a.difficulty}</span>
            </div>
            {a.best_score !== null && a.best_score !== undefined && (
              <p className="mt-2 inline-flex items-center gap-1 text-sm font-medium text-teal-700">
                <BarChart3 className="h-4 w-4" /> Best score: {a.best_score}%
              </p>
            )}
            <button className="btn-primary mt-4 w-full" onClick={() => navigate(`/student/assessments/${a.id}/take`)}>
              {a.best_score ? 'Retake assessment' : 'Start assessment'}
            </button>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Attempt history</h3>
        {history.length === 0 ? (
          <p className="mt-3 text-sm text-gray-400">No attempts yet.</p>
        ) : (
          <ul className="mt-3 divide-y divide-gray-100">
            {history.map(h => (
              <li key={h.id} className="flex items-center justify-between py-2 text-sm">
                <span className="text-gray-700">{h.assessment_title}</span>
                <span className="text-gray-500">{h.status === 'submitted' ? `${h.score_percentage}%` : 'In progress'}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
