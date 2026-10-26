import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { ShieldCheck } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import ConfirmDialog from '../../components/ConfirmDialog'
import { formatDate } from '../../utils/formatters'

const VISIBILITY_OPTIONS = [
  {
    value: 'public_to_verified_companies',
    title: 'Public to verified companies',
    text: 'Verified companies can discover and view your profile according to your granular consent choices below, even before you apply.',
  },
  {
    value: 'visible_after_application_only',
    title: 'Visible after application only',
    text: 'Companies can only see your detailed profile once you apply to one of their opportunities.',
  },
  {
    value: 'private',
    title: 'Private',
    text: 'Companies cannot browse or view your details at all. You can still browse and apply — once you apply, only the information you consent to below is shared with that company.',
  },
]

export default function PrivacySettings() {
  const [settings, setSettings] = useState(null)
  const [form, setForm] = useState(null)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/students/me/privacy').then(res => { setSettings(res.data); setForm(res.data) })
  }, [])

  const save = async () => {
    setSaving(true)
    try {
      const res = await api.put('/students/me/privacy', {
        profile_visibility: form.profile_visibility,
        allow_company_contact: form.allow_company_contact,
        allow_resume_view: form.allow_resume_view,
        allow_academic_details_view: form.allow_academic_details_view,
      })
      setSettings(res.data)
      setForm(res.data)
      toast.success('Privacy settings updated.')
    } catch {
      toast.error('Could not update privacy settings.')
    } finally {
      setSaving(false)
      setConfirmOpen(false)
    }
  }

  if (!form) return <LoadingSpinner />

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="page-title">Privacy Settings</h1>
        <p className="page-sub">
          Control exactly what companies can see about you. Last updated {formatDate(settings.consent_updated_at)}.
        </p>
      </div>

      <div className="card space-y-3 p-6">
        <h2 className="flex items-center gap-2 text-sm font-semibold text-gray-800">
          <ShieldCheck className="h-4 w-4 text-brand-600" /> Profile visibility
        </h2>
        {VISIBILITY_OPTIONS.map(opt => (
          <label key={opt.value} className={`flex cursor-pointer gap-3 rounded-xl border p-4 ${form.profile_visibility === opt.value ? 'border-brand-500 bg-brand-50' : 'border-gray-200'}`}>
            <input
              type="radio" className="mt-1"
              checked={form.profile_visibility === opt.value}
              onChange={() => setForm({ ...form, profile_visibility: opt.value })}
            />
            <div>
              <p className="text-sm font-semibold text-gray-800">{opt.title}</p>
              <p className="mt-0.5 text-xs text-gray-500">{opt.text}</p>
            </div>
          </label>
        ))}
      </div>

      <div className="card space-y-4 p-6">
        <h2 className="text-sm font-semibold text-gray-800">Granular consent</h2>
        <Toggle
          label="Allow verified companies to view my resume"
          checked={form.allow_resume_view}
          onChange={v => setForm({ ...form, allow_resume_view: v })}
        />
        <Toggle
          label="Allow verified companies to view my academic details (CGPA, department, year, graduation year)"
          checked={form.allow_academic_details_view}
          onChange={v => setForm({ ...form, allow_academic_details_view: v })}
        />
        <Toggle
          label="Allow verified companies to contact me directly"
          checked={form.allow_company_contact}
          onChange={v => setForm({ ...form, allow_company_contact: v })}
        />
      </div>

      <div className="card p-4 text-xs text-gray-500">
        By saving, you confirm you understand how your data will be shared under the selected visibility mode and consent choices above.
        You can change these settings at any time.
      </div>

      <button className="btn-primary" onClick={() => setConfirmOpen(true)}>Save privacy settings</button>

      <ConfirmDialog
        open={confirmOpen}
        title="Update privacy settings?"
        description="Your new visibility and consent choices will take effect immediately for all companies."
        confirmLabel={saving ? 'Saving…' : 'Yes, save'}
        onConfirm={save}
        onCancel={() => setConfirmOpen(false)}
      />
    </div>
  )
}

function Toggle({ label, checked, onChange }) {
  return (
    <label className="flex items-center justify-between gap-4">
      <span className="text-sm text-gray-700">{label}</span>
      <button
        type="button"
        onClick={() => onChange(!checked)}
        className={`relative h-6 w-11 shrink-0 rounded-full transition ${checked ? 'bg-brand-600' : 'bg-gray-300'}`}
      >
        <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition ${checked ? 'left-5' : 'left-0.5'}`} />
      </button>
    </label>
  )
}
