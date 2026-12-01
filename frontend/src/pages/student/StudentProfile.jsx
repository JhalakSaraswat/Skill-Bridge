import { forwardRef, useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { Trash2, Plus } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function StudentProfile() {
  const [profile, setProfile] = useState(null)
  const [projects, setProjects] = useState([])
  const [certificates, setCertificates] = useState([])
  const { register, handleSubmit, reset } = useForm()
  const [saving, setSaving] = useState(false)
  const [showProjectForm, setShowProjectForm] = useState(false)
  const [showCertForm, setShowCertForm] = useState(false)
  const projectForm = useForm()
  const certForm = useForm()

  const load = () => {
    api.get('/students/me/profile').then(res => { setProfile(res.data); reset(res.data) })
    api.get('/students/me/projects').then(res => setProjects(res.data))
    api.get('/students/me/certificates').then(res => setCertificates(res.data))
  }

  useEffect(() => { load() }, [])

  const onSubmit = async (data) => {
    if (!data.linkedin_url?.trim() || !data.github_url?.trim()) {
      toast.error('LinkedIn and GitHub profile URLs are required.')
      return
    }
    const validSocial = (value, domain) => {
      try { const u = new URL(value.trim()); const host = u.hostname.toLowerCase().replace(/^www\./, ''); return ['http:', 'https:'].includes(u.protocol) && (host === domain || host.endsWith(`.${domain}`)) } catch { return false }
    }
    if (!validSocial(data.linkedin_url, 'linkedin.com') || !validSocial(data.github_url, 'github.com')) {
      toast.error('Enter valid LinkedIn and GitHub profile URLs.')
      return
    }
    setSaving(true)
    try {
      const payload = { ...data }
      ;['year_of_study', 'graduation_year', 'cgpa'].forEach(k => {
        if (payload[k] === '') payload[k] = null
        else if (payload[k] !== null && payload[k] !== undefined) payload[k] = Number(payload[k])
      })
      const res = await api.put('/students/me/profile', payload)
      setProfile(res.data)
      toast.success('Profile updated.')
    } catch {
      toast.error('Could not update profile.')
    } finally {
      setSaving(false)
    }
  }

  const addProject = async (data) => {
    const res = await api.post('/students/me/projects', data)
    setProjects([...projects, res.data])
    projectForm.reset()
    setShowProjectForm(false)
    toast.success('Project added.')
  }

  const deleteProject = async (id) => {
    await api.delete(`/students/me/projects/${id}`)
    setProjects(projects.filter(p => p.id !== id))
  }

  const addCertificate = async (data) => {
    const res = await api.post('/students/me/certificates', data)
    setCertificates([...certificates, res.data])
    certForm.reset()
    setShowCertForm(false)
    toast.success('Certificate added.')
  }

  const deleteCertificate = async (id) => {
    await api.delete(`/students/me/certificates/${id}`)
    setCertificates(certificates.filter(c => c.id !== id))
  }

  if (!profile) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Your Profile</h1>
        <p className="page-sub">Profile completion: {profile.profile_completion_percentage}%</p>
        <div className="mt-2 h-2 w-full max-w-sm overflow-hidden rounded-full bg-gray-200">
          <div className="h-full bg-teal-500" style={{ width: `${profile.profile_completion_percentage}%` }} />
        </div>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="card space-y-4 p-6">
        <h2 className="text-sm font-semibold text-gray-800">Academic & personal details</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="College name" {...register('college_name')} />
          <Field label="Department" {...register('department')} />
          <Field label="Year of study" type="number" {...register('year_of_study')} />
          <Field label="Graduation year" type="number" {...register('graduation_year')} />
          <Field label="CGPA" type="number" step="0.01" {...register('cgpa')} />
          <Field label="Preferred role" {...register('preferred_role')} />
          <Field label="Preferred location" {...register('preferred_location')} />
        </div>
        <div>
          <label className="label-field">Bio</label>
          <textarea className="input-field" rows={3} {...register('bio')} />
        </div>
        <h2 className="pt-2 text-sm font-semibold text-gray-800">Links</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label={<><span>LinkedIn URL</span> <span className="text-red-600">*</span></>} type="url" required {...register('linkedin_url', { required: true })} />
          <Field label={<><span>GitHub URL</span> <span className="text-red-600">*</span></>} type="url" required {...register('github_url', { required: true })} />
          <Field label="Portfolio URL" {...register('portfolio_url')} />
          <Field label="Resume URL" {...register('resume_url')} />
        </div>
        <button className="btn-primary" disabled={saving}>{saving ? 'Saving…' : 'Save changes'}</button>
      </form>

      <div className="card p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-800">Projects</h2>
          <button className="btn-secondary text-xs" onClick={() => setShowProjectForm(!showProjectForm)}>
            <Plus className="h-3.5 w-3.5" /> Add project
          </button>
        </div>
        {showProjectForm && (
          <form onSubmit={projectForm.handleSubmit(addProject)} className="mt-4 space-y-3 rounded-xl bg-gray-50 p-4">
            <Field label="Title" {...projectForm.register('title', { required: true })} />
            <div>
              <label className="label-field">Description</label>
              <textarea className="input-field" rows={2} {...projectForm.register('description')} />
            </div>
            <Field label="Technologies" placeholder="React, Node.js, PostgreSQL" {...projectForm.register('technologies')} />
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="GitHub URL" {...projectForm.register('github_url')} />
              <Field label="Live URL" {...projectForm.register('live_url')} />
            </div>
            <button className="btn-primary text-xs">Save project</button>
          </form>
        )}
        <ul className="mt-4 space-y-3">
          {projects.map(p => (
            <li key={p.id} className="flex items-start justify-between rounded-lg border border-gray-200 p-3">
              <div>
                <p className="text-sm font-semibold text-gray-800">{p.title}</p>
                <p className="text-xs text-gray-500">{p.technologies}</p>
                <p className="mt-1 text-xs text-gray-500">{p.description}</p>
              </div>
              <button onClick={() => deleteProject(p.id)} className="text-gray-400 hover:text-red-500"><Trash2 className="h-4 w-4" /></button>
            </li>
          ))}
          {projects.length === 0 && <p className="text-sm text-gray-400">No projects added yet.</p>}
        </ul>
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-800">Certificates</h2>
          <button className="btn-secondary text-xs" onClick={() => setShowCertForm(!showCertForm)}>
            <Plus className="h-3.5 w-3.5" /> Add certificate
          </button>
        </div>
        {showCertForm && (
          <form onSubmit={certForm.handleSubmit(addCertificate)} className="mt-4 space-y-3 rounded-xl bg-gray-50 p-4">
            <Field label="Title" {...certForm.register('title', { required: true })} />
            <Field label="Issuer" {...certForm.register('issuer')} />
            <Field label="Credential URL" {...certForm.register('credential_url')} />
            <button className="btn-primary text-xs">Save certificate</button>
          </form>
        )}
        <ul className="mt-4 space-y-3">
          {certificates.map(c => (
            <li key={c.id} className="flex items-start justify-between rounded-lg border border-gray-200 p-3">
              <div>
                <p className="text-sm font-semibold text-gray-800">{c.title}</p>
                <p className="text-xs text-gray-500">{c.issuer}</p>
              </div>
              <button onClick={() => deleteCertificate(c.id)} className="text-gray-400 hover:text-red-500"><Trash2 className="h-4 w-4" /></button>
            </li>
          ))}
          {certificates.length === 0 && <p className="text-sm text-gray-400">No certificates added yet.</p>}
        </ul>
      </div>
    </div>
  )
}

const Field = forwardRef(function Field({ label, ...rest }, ref) {
  return (
    <div>
      <label className="label-field">{label}</label>
      <input ref={ref} className="input-field" {...rest} />
    </div>
  )
})
