import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import AssessmentQuestion from '../../components/AssessmentQuestion'

export default function TakeAssessment() {
  const { assessmentId } = useParams()
  const navigate = useNavigate()
  const [attempt, setAttempt] = useState(null)
  const [answers, setAnswers] = useState({})
  const [index, setIndex] = useState(0)
  const [result, setResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    api.post(`/assessments/${assessmentId}/start`).then(res => setAttempt(res.data))
  }, [assessmentId])

  if (result) {
    return (
      <div className="mx-auto max-w-lg space-y-6">
        <div className="card p-8 text-center">
          <p className="text-sm font-medium text-gray-500">{result.assessment_title}</p>
          <p className="mt-3 text-5xl font-extrabold text-brand-600">{result.score_percentage}%</p>
          <p className="mt-2 text-sm text-gray-600">{result.correct_answers} of {result.total_questions} correct</p>
          <p className="mt-4 text-sm font-medium text-gray-800">{result.performance_message}</p>
          <ul className="mt-4 space-y-1 text-left text-sm text-gray-600">
            {result.recommended_next_steps.map((s, i) => <li key={i}>• {s}</li>)}
          </ul>
          <div className="mt-6 flex justify-center gap-3">
            <button className="btn-secondary" onClick={() => navigate('/student/assessments')}>Back to assessments</button>
            <button className="btn-primary" onClick={() => navigate('/student/recommendations')}>View recommendations</button>
          </div>
        </div>
      </div>
    )
  }

  if (!attempt) return <LoadingSpinner label="Starting your assessment…" />

  const question = attempt.questions[index]
  const total = attempt.questions.length
  const isLast = index === total - 1
  const answeredCount = Object.keys(answers).length

  const submit = async () => {
    setSubmitting(true)
    try {
      const payload = { answers: Object.entries(answers).map(([qid, opt]) => ({ question_id: Number(qid), selected_option: opt })) }
      const res = await api.post(`/assessments/attempts/${attempt.attempt_id}/submit`, payload)
      setResult(res.data)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not submit assessment.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <div className="h-2 w-full overflow-hidden rounded-full bg-gray-200">
        <div className="h-full bg-brand-600 transition-all" style={{ width: `${((index + 1) / total) * 100}%` }} />
      </div>
      <AssessmentQuestion
        question={question} index={index} total={total}
        selected={answers[question.id]}
        onSelect={(opt) => setAnswers({ ...answers, [question.id]: opt })}
      />
      <div className="flex justify-between">
        <button className="btn-secondary" disabled={index === 0} onClick={() => setIndex(i => i - 1)}>Previous</button>
        {isLast ? (
          <button className="btn-primary" disabled={submitting || answeredCount < total} onClick={submit}>
            {submitting ? 'Submitting…' : `Submit (${answeredCount}/${total} answered)`}
          </button>
        ) : (
          <button className="btn-primary" onClick={() => setIndex(i => i + 1)}>Next</button>
        )}
      </div>
    </div>
  )
}
