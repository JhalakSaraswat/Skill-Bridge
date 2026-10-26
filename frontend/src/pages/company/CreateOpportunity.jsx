import { useEffect, useState } from 'react'
import { useForm, useFieldArray } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Plus, Trash2 } from 'lucide-react'
import api from '../../api/axios'

export default function CreateOpportunity() {
  const [skills, setSkills] = useState([])
  const navigate = useNavigate()
  const { register, control, handleSubmit } = useForm({
    defaultValues: {
      opportunity_type: 'internship', work_mode: 'onsite', openings: 1, status: 'active',
      required_skills: [{ skill_id: '', required_level: 3, importance_weight: 3, is_mandatory: false }],
    },
  })
  const { fields, append, remove } = useFieldArray({ control, name: 'required_skills' })
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => { api.get('/skills').then(res => setSkills(res.data)) }, [])

  const onSubmit = async (data) => {
    setSubmitting(true)
    try {
      const payload = {
        ...data,
        openings: Number(data.openings),
        minimum_cgpa: data.minimum_cgpa ? Number(data.minimum_cgpa) : null,
        deadline: data.deadline ? new Date(data.deadline).toISOString() : null,
        required_skills: data.required_skills
          .filter(s => s.skill_id)
          .map(s => ({
            skill_id: Number(s.skill_id), required_level: Number(s.required_level),
            importance_weight: Number(s.importance_weight), is_mandatory: !!s.is_mandatory,
          })),
      }
      await api.post('/opportunities', payload)
      toast.success('Opportunity created!')
      navigate('/company/opportunities')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not create opportunity.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="page-title">Create Opportunity</h1>

      <form onSubmit={handleSubmit(onSubmit)} className="card space-y-4 p-6">
        <div>
          <label className="label-field">Title</label>
          <input className="input-field" {...register('title', { required: true })} />
        </div>
        <div>
          <label className="label-field">Description</label>
          <textarea className="input-field" rows={4} {...register('description')} />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label-field">Type</label>
            <select className="input-field" {...register('opportunity_type')}>
              <option value="internship">Internship</option>
              <option value="full_time">Full-time</option>
            </select>
          </div>
          <div>
            <label className="label-field">Work mode</label>
            <select className="input-field" {...register('work_mode')}>
              <option value="onsite">Onsite</option>
              <option value="hybrid">Hybrid</option>
              <option value="remote">Remote</option>
            </select>
          </div>
          <div>
            <label className="label-field">Location</label>
            <input className="input-field" {...register('location')} />
          </div>
          <div>
            <label className="label-field">Stipend / Salary</label>
            <input className="input-field" {...register('stipend_or_salary')} />
          </div>
          <div>
            <label className="label-field">Duration</label>
            <input className="input-field" {...register('duration')} placeholder="e.g. 6 months" />
          </div>
          <div>
            <label className="label-field">Openings</label>
            <input type="number" min={1} className="input-field" {...register('openings')} />
          </div>
          <div>
            <label className="label-field">Minimum CGPA (optional)</label>
            <input type="number" step="0.1" className="input-field" {...register('minimum_cgpa')} />
          </div>
          <div>
            <label className="label-field">Allowed departments (comma-separated, optional)</label>
            <input className="input-field" {...register('allowed_departments')} />
          </div>
          <div>
            <label className="label-field">Application deadline</label>
            <input type="date" className="input-field" {...register('deadline')} />
          </div>
          <div>
            <label className="label-field">Status</label>
            <select className="input-field" {...register('status')}>
              <option value="active">Active</option>
              <option value="draft">Draft</option>
            </select>
          </div>
        </div>

        <div>
          <div className="flex items-center justify-between">
            <label className="label-field mb-0">Required skills</label>
            <button type="button" className="btn-secondary text-xs"
              onClick={() => append({ skill_id: '', required_level: 3, importance_weight: 3, is_mandatory: false })}>
              <Plus className="h-3.5 w-3.5" /> Add skill
            </button>
          </div>
          <div className="mt-3 space-y-3">
            {fields.map((field, idx) => (
              <div key={field.id} className="grid grid-cols-12 items-center gap-2 rounded-lg bg-gray-50 p-3">
                <select className="input-field col-span-4" {...register(`required_skills.${idx}.skill_id`)}>
                  <option value="">Select skill…</option>
                  {skills.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                </select>
                <div className="col-span-2">
                  <input type="number" min={1} max={5} placeholder="Level" className="input-field" {...register(`required_skills.${idx}.required_level`)} />
                </div>
                <div className="col-span-2">
                  <input type="number" min={1} max={5} placeholder="Weight" className="input-field" {...register(`required_skills.${idx}.importance_weight`)} />
                </div>
                <label className="col-span-3 flex items-center gap-2 text-xs text-gray-600">
                  <input type="checkbox" {...register(`required_skills.${idx}.is_mandatory`)} /> Mandatory
                </label>
                <button type="button" className="col-span-1 text-gray-400 hover:text-red-500" onClick={() => remove(idx)}>
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        </div>

        <button className="btn-primary" disabled={submitting}>{submitting ? 'Creating…' : 'Create opportunity'}</button>
      </form>
    </div>
  )
}
