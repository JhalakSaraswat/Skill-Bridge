import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Plus, Trash2 } from 'lucide-react'
import api from '../../api/axios'

const emptyQuestion = () => ({ question_text: '', option_a: '', option_b: '', option_c: '', option_d: '', correct_option: 'A', explanation: '' })

export default function ManageAssessments() {
  const [skills, setSkills] = useState([])
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ title: '', skill_id: '', description: '', difficulty: 'beginner', duration_minutes: 15, questions: [emptyQuestion()] })

  const load = () => {
    api.get('/skills').then(res => setSkills(res.data))
  }

  useEffect(() => { load() }, [])

  const addQuestion = () => setForm({ ...form, questions: [...form.questions, emptyQuestion()] })
  const updateQuestion = (idx, field, value) => {
    const qs = [...form.questions]
    qs[idx] = { ...qs[idx], [field]: value }
    setForm({ ...form, questions: qs })
  }
  const removeQuestion = (idx) => setForm({ ...form, questions: form.questions.filter((_, i) => i !== idx) })

  const submit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/admin/assessments', { ...form, skill_id: Number(form.skill_id), duration_minutes: Number(form.duration_minutes) })
      toast.success('Assessment created.')
      setShowForm(false)
      setForm({ title: '', skill_id: '', description: '', difficulty: 'beginner', duration_minutes: 15, questions: [emptyQuestion()] })
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not create assessment.')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="page-title">Manage Assessments</h1>
        <button className="btn-primary" onClick={() => setShowForm(!showForm)}><Plus className="h-4 w-4" /> New assessment</button>
      </div>

      <p className="page-sub">
        Manage the Python and SQL Fundamentals assessments (seeded), or create new skill assessments below.
        Full listing and per-attempt review is available via the API; this screen focuses on assessment creation.
      </p>

      {showForm && (
        <form onSubmit={submit} className="card space-y-4 p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label-field">Title</label>
              <input className="input-field" value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} required />
            </div>
            <div>
              <label className="label-field">Skill</label>
              <select className="input-field" value={form.skill_id} onChange={e => setForm({ ...form, skill_id: e.target.value })} required>
                <option value="">Select skill…</option>
                {skills.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
            </div>
            <div>
              <label className="label-field">Difficulty</label>
              <select className="input-field" value={form.difficulty} onChange={e => setForm({ ...form, difficulty: e.target.value })}>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
            <div>
              <label className="label-field">Duration (minutes)</label>
              <input type="number" className="input-field" value={form.duration_minutes} onChange={e => setForm({ ...form, duration_minutes: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="label-field">Description</label>
            <textarea className="input-field" rows={2} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} />
          </div>

          <div>
            <div className="flex items-center justify-between">
              <label className="label-field mb-0">Questions</label>
              <button type="button" className="btn-secondary text-xs" onClick={addQuestion}><Plus className="h-3.5 w-3.5" /> Add question</button>
            </div>
            <div className="mt-3 space-y-4">
              {form.questions.map((q, idx) => (
                <div key={idx} className="rounded-xl bg-gray-50 p-4">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-semibold text-gray-500">Question {idx + 1}</p>
                    <button type="button" onClick={() => removeQuestion(idx)} className="text-gray-400 hover:text-red-500"><Trash2 className="h-3.5 w-3.5" /></button>
                  </div>
                  <input className="input-field mt-2" placeholder="Question text" value={q.question_text} onChange={e => updateQuestion(idx, 'question_text', e.target.value)} required />
                  <div className="mt-2 grid gap-2 sm:grid-cols-2">
                    <input className="input-field" placeholder="Option A" value={q.option_a} onChange={e => updateQuestion(idx, 'option_a', e.target.value)} required />
                    <input className="input-field" placeholder="Option B" value={q.option_b} onChange={e => updateQuestion(idx, 'option_b', e.target.value)} required />
                    <input className="input-field" placeholder="Option C" value={q.option_c} onChange={e => updateQuestion(idx, 'option_c', e.target.value)} required />
                    <input className="input-field" placeholder="Option D" value={q.option_d} onChange={e => updateQuestion(idx, 'option_d', e.target.value)} required />
                  </div>
                  <div className="mt-2 grid gap-2 sm:grid-cols-2">
                    <select className="input-field" value={q.correct_option} onChange={e => updateQuestion(idx, 'correct_option', e.target.value)}>
                      <option value="A">Correct: A</option>
                      <option value="B">Correct: B</option>
                      <option value="C">Correct: C</option>
                      <option value="D">Correct: D</option>
                    </select>
                    <input className="input-field" placeholder="Explanation" value={q.explanation} onChange={e => updateQuestion(idx, 'explanation', e.target.value)} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button className="btn-primary">Save assessment</button>
        </form>
      )}
    </div>
  )
}
