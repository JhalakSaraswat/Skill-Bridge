import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CompanyProfile() {
  const [profile, setProfile] = useState(null)
  const { register, handleSubmit, reset } = useForm()
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/company/me/profile').then(res => { setProfile(res.data); reset(res.data) })
  }, [reset])

  const onSubmit = async (data) => {
    setSaving(true)
    try {
      const res = await api.put('/company/me/profile', data)
      setProfile(res.data)
      toast.success('Company profile updated.')
    } catch {
      toast.error('Could not update profile.')
    } finally {
      setSaving(false)
    }
  }

  if (!profile) return <LoadingSpinner />

  return (
    <div className="max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="page-title">Company Profile</h1>
        <span className={`badge ${profile.is_verified ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}`}>
          {profile.is_verified ? 'Verified' : 'Pending verification'}
        </span>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="card space-y-4 p-6">
        <Field label="Company name" {...register('company_name', { required: true })} />
        <Field label="Website" {...register('company_website')} />
        <div>
          <label className="label-field">Description</label>
          <textarea className="input-field" rows={3} {...register('company_description')} />
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Industry" {...register('industry')} />
          <Field label="Company size" placeholder="e.g. 51-200" {...register('company_size')} />
          <Field label="Headquarters location" {...register('headquarters_location')} />
          <Field label="Logo URL" {...register('logo_url')} />
          <Field label={<><span>LinkedIn Profile</span> <span className="text-red-600">*</span></>} type="url" required {...register('linkedin_url', { required: true })} />
          <Field label={<><span>GitHub Profile</span> <span className="text-red-600">*</span></>} type="url" required {...register('github_url', { required: true })} />
        </div>
        <button className="btn-primary" disabled={saving}>{saving ? 'Saving…' : 'Save changes'}</button>
      </form>
    </div>
  )
}

function Field({ label, ...rest }) {
  return (
    <div>
      <label className="label-field">{label}</label>
      <input className="input-field" {...rest} />
    </div>
  )
}
