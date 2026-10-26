import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { CheckCircle2 } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'

const PRIORITY_META = {
  high: { label: 'High priority', cls: 'bg-red-50 border-red-200' },
  medium: { label: 'Medium priority', cls: 'bg-amber-50 border-amber-200' },
  low: { label: 'Low priority', cls: 'bg-gray-50 border-gray-200' },
}

export default function RecommendationsPage() {
  const [recs, setRecs] = useState(null)

  const load = () => api.get('/students/me/recommendations').then(res => setRecs(res.data))
  useEffect(() => { load() }, [])

  const complete = async (id) => {
    await api.put(`/students/me/recommendations/${id}/complete`)
    toast.success('Marked as completed.')
    load()
  }

  if (!recs) return <LoadingSpinner />

  const active = recs.filter(r => !r.is_completed)
  const grouped = ['high', 'medium', 'low'].map(p => ({ priority: p, items: active.filter(r => r.priority === p) }))

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Recommendations</h1>
        <p className="page-sub">Actionable next steps generated from your skill gaps and assessment results.</p>
      </div>

      {active.length === 0 ? (
        <EmptyState title="No open recommendations" description="Great! Explore opportunities or take an assessment to generate more." />
      ) : (
        grouped.map(g => g.items.length > 0 && (
          <div key={g.priority}>
            <h3 className="mb-3 text-sm font-semibold text-gray-700">{PRIORITY_META[g.priority].label}</h3>
            <div className="space-y-3">
              {g.items.map(r => (
                <div key={r.id} className={`card flex items-start justify-between gap-4 border p-5 ${PRIORITY_META[g.priority].cls}`}>
                  <div>
                    <p className="text-sm font-semibold text-gray-900">{r.title}</p>
                    <p className="mt-1 text-sm text-gray-600">{r.description}</p>
                    <span className="mt-2 inline-block rounded-full bg-white px-2.5 py-1 text-xs font-medium capitalize text-gray-600 shadow-sm">{r.resource_type}</span>
                  </div>
                  <button onClick={() => complete(r.id)} className="shrink-0 text-gray-400 hover:text-teal-600" title="Mark as complete">
                    <CheckCircle2 className="h-5 w-5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  )
}
