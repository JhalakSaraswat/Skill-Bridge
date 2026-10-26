import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import StatusBadge from '../../components/StatusBadge'

const STATUS_OPTIONS = ['applied', 'shortlisted', 'assessment', 'interview', 'selected', 'rejected', 'internship_completed']

export default function ApplicantsPage() {
  const { opportunityId } = useParams()
  const [applicants, setApplicants] = useState(null)
  const [candidate, setCandidate] = useState(null)
  const [feedbackTarget, setFeedbackTarget] = useState(null)

  const load = () => {
    const url = opportunityId ? `/company/opportunities/${opportunityId}/applicants` : '/company/applications'
    api.get(url).then(res => setApplicants(res.data))
  }
  useEffect(() => { load() }, [opportunityId])

  const updateStatus = async (id, status) => {
    await api.put(`/company/applications/${id}/status`, { status })
    toast.success('Status updated.')
    load()
  }

  const completeInternship = async (id) => {
    await api.put(`/company/applications/${id}/complete-internship`)
    toast.success('Marked as internship completed.')
    load()
  }

  const viewCandidate = async (id) => {
    const res = await api.get(`/company/applications/${id}/candidate`)
    setCandidate(res.data)
  }

  if (!applicants) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <h1 className="page-title">Applicants</h1>

      {applicants.length === 0 ? (
        <EmptyState title="No applicants yet" description="Applicants will appear here once students apply." />
      ) : (
        <div className="space-y-3">
          {applicants.map(a => (
            <div key={a.id} className="card flex flex-wrap items-center justify-between gap-4 p-5">
              <div>
                <p className="text-sm font-semibold text-gray-900">{a.student_name}</p>
                <p className="text-xs text-gray-500">{a.opportunity_title}</p>
              </div>
              <div className="flex flex-wrap items-center gap-3">
                <span className="text-sm font-semibold text-brand-700">{Math.round(a.match_score)}% match</span>
                <StatusBadge status={a.status} />
                <select
                  className="rounded-lg border border-gray-300 px-2 py-1.5 text-xs"
                  value={a.status}
                  onChange={e => updateStatus(a.id, e.target.value)}
                >
                  {STATUS_OPTIONS.map(s => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
                </select>
                <button className="text-xs font-medium text-brand-600" onClick={() => viewCandidate(a.id)}>View candidate</button>
                {a.status !== 'internship_completed' && (
                  <button className="text-xs font-medium text-teal-600" onClick={() => completeInternship(a.id)}>Complete internship</button>
                )}
                {['interview', 'selected', 'internship_completed'].includes(a.status) && (
                  <button className="text-xs font-medium text-gray-600" onClick={() => setFeedbackTarget(a.id)}>Feedback</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {candidate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4" onClick={() => setCandidate(null)}>
          <div className="max-h-[85vh] w-full max-w-md overflow-y-auto rounded-2xl bg-white p-6" onClick={e => e.stopPropagation()}>
            {!candidate.visible ? (
              <p className="text-sm text-gray-600">{candidate.message}</p>
            ) : (
              <div className="space-y-3">
                <h3 className="text-lg font-semibold text-gray-900">{candidate.full_name}</h3>
                <p className="page-sub">{candidate.preferred_role}</p>
                <p className="text-sm text-gray-600">{candidate.bio}</p>
                {candidate.academic_details_hidden ? (
                  <p className="text-xs italic text-gray-400">Academic details hidden by candidate.</p>
                ) : (
                  <p className="text-sm text-gray-700">{candidate.college_name} · {candidate.department} · Year {candidate.year_of_study} · CGPA {candidate.cgpa}</p>
                )}
                {candidate.resume_hidden ? (
                  <p className="text-xs italic text-gray-400">Resume hidden by candidate.</p>
                ) : candidate.resume_url && (
                  <a href={candidate.resume_url} target="_blank" rel="noreferrer" className="text-sm font-medium text-brand-600">View resume</a>
                )}
                {candidate.contact_hidden ? (
                  <p className="text-xs italic text-gray-400">Contact details hidden by candidate.</p>
                ) : (
                  <p className="text-sm text-gray-700">Email: {candidate.contact_email}</p>
                )}
              </div>
            )}
            <button className="btn-secondary mt-5 w-full" onClick={() => setCandidate(null)}>Close</button>
          </div>
        </div>
      )}

      {feedbackTarget && (
        <FeedbackModal applicationId={feedbackTarget} onClose={() => setFeedbackTarget(null)} />
      )}
    </div>
  )
}

function FeedbackModal({ applicationId, onClose }) {
  const [form, setForm] = useState({
    feedback_stage: 'interview', technical_skills_rating: 3, communication_rating: 3,
    problem_solving_rating: 3, teamwork_rating: 3, professionalism_rating: 3,
    strengths: '', improvement_areas: '', recommended_skills: '', comments: '', is_visible_to_student: true,
  })
  const [submitting, setSubmitting] = useState(false)

  const submit = async () => {
    setSubmitting(true)
    try {
      await api.post(`/company/applications/${applicationId}/feedback`, form)
      toast.success('Feedback submitted.')
      onClose()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not submit feedback.')
    } finally {
      setSubmitting(false)
    }
  }

  const ratingFields = [
    ['technical_skills_rating', 'Technical Skills'], ['communication_rating', 'Communication'],
    ['problem_solving_rating', 'Problem Solving'], ['teamwork_rating', 'Teamwork'], ['professionalism_rating', 'Professionalism'],
  ]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4" onClick={onClose}>
      <div className="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-white p-6" onClick={e => e.stopPropagation()}>
        <h3 className="text-lg font-semibold text-gray-900">Submit Feedback</h3>
        <div className="mt-4 space-y-3">
          <div>
            <label className="label-field">Feedback stage</label>
            <select className="input-field" value={form.feedback_stage} onChange={e => setForm({ ...form, feedback_stage: e.target.value })}>
              <option value="interview">Interview</option>
              <option value="internship_completion">Internship completion</option>
              <option value="final_selection">Final selection</option>
            </select>
          </div>
          {ratingFields.map(([key, label]) => (
            <div key={key} className="flex items-center justify-between">
              <label className="text-sm text-gray-700">{label}</label>
              <input type="number" min={1} max={5} className="w-16 rounded-lg border border-gray-300 px-2 py-1 text-center text-sm"
                value={form[key]} onChange={e => setForm({ ...form, [key]: Number(e.target.value) })} />
            </div>
          ))}
          <textarea className="input-field" rows={2} placeholder="Strengths" value={form.strengths} onChange={e => setForm({ ...form, strengths: e.target.value })} />
          <textarea className="input-field" rows={2} placeholder="Improvement areas" value={form.improvement_areas} onChange={e => setForm({ ...form, improvement_areas: e.target.value })} />
          <input className="input-field" placeholder="Recommended skills (comma-separated)" value={form.recommended_skills} onChange={e => setForm({ ...form, recommended_skills: e.target.value })} />
          <textarea className="input-field" rows={2} placeholder="Comments" value={form.comments} onChange={e => setForm({ ...form, comments: e.target.value })} />
          <label className="flex items-center gap-2 text-sm text-gray-700">
            <input type="checkbox" checked={form.is_visible_to_student} onChange={e => setForm({ ...form, is_visible_to_student: e.target.checked })} />
            Visible to student
          </label>
        </div>
        <div className="mt-5 flex justify-end gap-3">
          <button className="btn-secondary" onClick={onClose}>Cancel</button>
          <button className="btn-primary" disabled={submitting} onClick={submit}>{submitting ? 'Submitting…' : 'Submit feedback'}</button>
        </div>
      </div>
    </div>
  )
}
