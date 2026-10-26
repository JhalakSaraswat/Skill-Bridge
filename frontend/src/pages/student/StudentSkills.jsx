import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Trash2, Plus } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'

export default function StudentSkills() {
  const [skills, setSkills] = useState(null)
  const [allSkills, setAllSkills] = useState([])
  const [selectedSkill, setSelectedSkill] = useState('')
  const [level, setLevel] = useState(3)

  const load = () => {
    api.get('/students/me/skills').then(res => setSkills(res.data))
    api.get('/skills').then(res => setAllSkills(res.data))
  }
 useEffect(() => { load() }, [])

  const addSkill = async () => {
    if (!selectedSkill) return
    try {
      const res = await api.post('/students/me/skills', { skill_id: Number(selectedSkill), proficiency_level: Number(level) })
      setSkills([...skills, res.data])
      setSelectedSkill('')
      toast.success('Skill added.')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not add skill.')
    }
  }

  const updateLevel = async (skillId, newLevel) => {
    const res = await api.put(`/students/me/skills/${skillId}`, { proficiency_level: Number(newLevel) })
    setSkills(skills.map(s => s.skill_id === skillId ? res.data : s))
  }

  const deleteSkill = async (skillId) => {
    await api.delete(`/students/me/skills/${skillId}`)
    setSkills(skills.filter(s => s.skill_id !== skillId))
  }

  if (!skills) return <LoadingSpinner />

  const addedIds = new Set(skills.map(s => s.skill_id))
  const availableSkills = allSkills.filter(s => !addedIds.has(s.id))
  const grouped = skills.reduce((acc, s) => {
    const cat = s.category || 'Other'
    acc[cat] = acc[cat] || []
    acc[cat].push(s)
    return acc
  }, {})

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">My Skills</h1>
        <p className="page-sub">Add skills and self-rate your proficiency, or verify them with an assessment.</p>
      </div>

      <div className="card flex flex-wrap items-end gap-3 p-5">
        <div className="min-w-[200px] flex-1">
          <label className="label-field">Skill</label>
          <select className="input-field" value={selectedSkill} onChange={e => setSelectedSkill(e.target.value)}>
            <option value="">Select a skill…</option>
            {availableSkills.map(s => <option key={s.id} value={s.id}>{s.name} ({s.category})</option>)}
          </select>
        </div>
        <div className="w-32">
          <label className="label-field">Proficiency (0-5)</label>
          <input type="number" min={0} max={5} className="input-field" value={level} onChange={e => setLevel(e.target.value)} />
        </div>
        <button className="btn-primary" onClick={addSkill}><Plus className="h-4 w-4" /> Add skill</button>
      </div>

      {skills.length === 0 ? (
        <EmptyState title="No skills added yet" description="Add your first skill above to start building your profile." />
      ) : (
        Object.entries(grouped).map(([category, items]) => (
          <div key={category} className="card p-5">
            <h3 className="text-sm font-semibold text-gray-800">{category}</h3>
            <div className="mt-3 space-y-2">
              {items.map(s => (
                <div key={s.id} className="flex items-center justify-between rounded-lg border border-gray-200 p-3">
                  <div>
                    <p className="text-sm font-medium text-gray-800">
                      {s.skill_name}
                      {s.is_verified && <span className="ml-2 rounded-full bg-teal-100 px-2 py-0.5 text-[10px] font-semibold text-teal-700">Verified</span>}
                    </p>
                    <p className="text-xs text-gray-400 capitalize">Source: {s.source.replace('_', ' ')}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <input
                      type="number" min={0} max={5} value={s.proficiency_level}
                      onChange={e => updateLevel(s.skill_id, e.target.value)}
                      className="w-16 rounded-lg border border-gray-300 px-2 py-1 text-center text-sm"
                    />
                    <button onClick={() => deleteSkill(s.skill_id)} className="text-gray-400 hover:text-red-500">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  )
}
