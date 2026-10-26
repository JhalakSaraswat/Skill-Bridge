import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Plus, Trash2 } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

const SKILL_CATEGORIES = [
  'Programming', 'Web Development', 'Data Science', 'Artificial Intelligence',
  'Databases', 'Cloud Computing', 'Cybersecurity', 'Soft Skills', 'Design', 'Business and Finance',
]

export default function ManageSkills() {
  const [skills, setSkills] = useState(null)
  const [form, setForm] = useState({ name: '', category: '', description: '' })

  const load = () => api.get('/skills').then(res => setSkills(res.data))
  useEffect(() => { load() }, [])

  const addSkill = async (e) => {
    e.preventDefault()
    if (!form.name) return
    try {
      await api.post('/skills', form)
      toast.success('Skill added.')
      setForm({ name: '', category: '', description: '' })
      load()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not add skill.')
    }
  }

  const removeSkill = async (id) => {
    await api.delete(`/skills/${id}`)
    toast.success('Skill removed.')
    load()
  }

  if (!skills) return <LoadingSpinner />

  const grouped = skills.reduce((acc, s) => {
    const cat = s.category || 'Other'
    acc[cat] = acc[cat] || []
    acc[cat].push(s)
    return acc
  }, {})

  return (
    <div className="space-y-6">
      <h1 className="page-title">Manage Skills</h1>

      <form onSubmit={addSkill} className="card flex flex-wrap items-end gap-3 p-5">
        <div className="min-w-[180px] flex-1">
          <label className="label-field">Skill name</label>
          <input className="input-field" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} />
        </div>
        <div className="min-w-[180px]">
          <label className="label-field">Category</label>
          <input className="input-field" list="categories" value={form.category} onChange={e => setForm({ ...form, category: e.target.value })} />
          <datalist id="categories">
            {SKILL_CATEGORIES.map(c => <option key={c} value={c} />)}
          </datalist>
        </div>
        <button className="btn-primary"><Plus className="h-4 w-4" /> Add skill</button>
      </form>

      {Object.entries(grouped).map(([category, items]) => (
        <div key={category} className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">{category}</h3>
          <div className="mt-3 flex flex-wrap gap-2">
            {items.map(s => (
              <span key={s.id} className="inline-flex items-center gap-1.5 rounded-full border border-gray-200 bg-white px-3 py-1.5 text-xs text-gray-700">
                {s.name}
                <button onClick={() => removeSkill(s.id)} className="text-gray-400 hover:text-red-500"><Trash2 className="h-3 w-3" /></button>
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
