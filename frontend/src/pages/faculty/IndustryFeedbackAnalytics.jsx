import { useEffect, useState } from 'react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function IndustryFeedbackAnalytics() {
  const [data, setData] = useState(null)

  useEffect(() => { api.get('/faculty/feedback-analytics').then(res => setData(res.data)) }, [])
  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Industry Feedback Analytics</h1>
        <p className="page-sub">Anonymized and aggregated — no student names or unaggregated personal comments are ever shown here.</p>
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Average ratings</h3>
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
          {Object.entries(data.average_ratings).map(([key, value]) => (
            <div key={key} className="rounded-lg bg-gray-50 p-4 text-center">
              <p className="text-xl font-bold text-brand-600">{value}/5</p>
              <p className="mt-1 text-[11px] capitalize text-gray-500">{key.replace('_', ' ')}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Common recommended skills</h3>
          <ul className="mt-3 flex flex-wrap gap-2">
            {data.common_recommended_skills.length === 0 ? (
              <p className="text-sm text-gray-400">No data yet.</p>
            ) : data.common_recommended_skills.map(s => (
              <li key={s.label} className="rounded-full bg-brand-50 px-3 py-1.5 text-xs text-brand-700">{s.label} ({s.value})</li>
            ))}
          </ul>
        </div>
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Common improvement areas</h3>
          <ul className="mt-3 flex flex-wrap gap-2">
            {data.common_improvement_areas.length === 0 ? (
              <p className="text-sm text-gray-400">No data yet.</p>
            ) : data.common_improvement_areas.map(s => (
              <li key={s.label} className="rounded-full bg-amber-50 px-3 py-1.5 text-xs text-amber-700">{s.label} ({s.value})</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
