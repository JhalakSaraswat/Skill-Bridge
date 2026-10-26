import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function ReportsPage() {
  const [skillDemand, setSkillDemand] = useState(null)
  const [placement, setPlacement] = useState(null)
  const [feedbackAnalytics, setFeedbackAnalytics] = useState(null)

  useEffect(() => {
    api.get('/admin/reports/skill-demand').then(res => setSkillDemand(res.data.skill_demand))
    api.get('/admin/reports/placement').then(res => setPlacement(res.data.application_funnel))
    api.get('/admin/reports/feedback-analytics').then(res => setFeedbackAnalytics(res.data))
  }, [])

  if (!skillDemand || !placement || !feedbackAnalytics) return <LoadingSpinner />

  const exportCsv = (rows, filename) => {
    const header = 'label,value\n'
    const body = rows.map(r => `${r.label},${r.value}`).join('\n')
    const blob = new Blob([header + body], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      <h1 className="page-title">Reports</h1>

      <div className="card p-5">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-gray-800">Skill demand</h3>
          <button className="btn-secondary text-xs" onClick={() => exportCsv(skillDemand, 'skill-demand.csv')}>Export CSV</button>
        </div>
        <div className="mt-4 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={skillDemand} layout="vertical" margin={{ left: 24 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis type="number" allowDecimals={false} />
              <YAxis dataKey="label" type="category" width={100} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="value" fill="#4a67d8" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card p-5">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-gray-800">Application / placement funnel</h3>
          <button className="btn-secondary text-xs" onClick={() => exportCsv(placement, 'placement-funnel.csv')}>Export CSV</button>
        </div>
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={placement}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="#1fae87" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Industry feedback analytics</h3>
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
          {Object.entries(feedbackAnalytics.average_ratings).map(([key, value]) => (
            <div key={key} className="rounded-lg bg-gray-50 p-3 text-center">
              <p className="text-lg font-bold text-brand-600">{value}/5</p>
              <p className="text-[11px] capitalize text-gray-500">{key.replace('_', ' ')}</p>
            </div>
          ))}
        </div>
        <div className="mt-5 grid gap-4 sm:grid-cols-2">
          <div>
            <p className="text-xs font-semibold text-gray-600">Common recommended skills</p>
            <ul className="mt-2 flex flex-wrap gap-2">
              {feedbackAnalytics.common_recommended_skills.map(s => (
                <li key={s.label} className="rounded-full bg-brand-50 px-2.5 py-1 text-xs text-brand-700">{s.label} ({s.value})</li>
              ))}
            </ul>
          </div>
          <div>
            <p className="text-xs font-semibold text-gray-600">Common improvement areas</p>
            <ul className="mt-2 flex flex-wrap gap-2">
              {feedbackAnalytics.common_improvement_areas.map(s => (
                <li key={s.label} className="rounded-full bg-amber-50 px-2.5 py-1 text-xs text-amber-700">{s.label} ({s.value})</li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
