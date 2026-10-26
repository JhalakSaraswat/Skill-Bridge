import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import StatusBadge from '../../components/StatusBadge'
import ConfirmDialog from '../../components/ConfirmDialog'
import { formatDate } from '../../utils/formatters'

export default function ManageOpportunities() {
  const [opportunities, setOpportunities] = useState(null)
  const [toDelete, setToDelete] = useState(null)

  const load = () => api.get('/company/me/opportunities').then(res => setOpportunities(res.data))
  

  const closeOpportunity = async (id) => {
    await api.put(`/opportunities/${id}`, { status: 'closed' })
    toast.success('Opportunity closed.')
    load()
  }

  const deleteOpportunity = async () => {
    await api.delete(`/opportunities/${toDelete}`)
    toast.success('Opportunity deleted.')
    setToDelete(null)
    load()
  }

  if (!opportunities) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="page-title">Manage Opportunities</h1>
        <Link to="/company/opportunities/new" className="btn-primary">New opportunity</Link>
      </div>

      {opportunities.length === 0 ? (
        <EmptyState title="No opportunities yet" description="Create your first opportunity to start receiving applications." />
      ) : (
        <div className="space-y-3">
          {opportunities.map(o => (
            <div key={o.id} className="card flex flex-wrap items-center justify-between gap-4 p-5">
              <div>
                <p className="text-sm font-semibold text-gray-900">{o.title}</p>
                <p className="text-xs text-gray-500">{o.location} · Deadline {formatDate(o.deadline)} · {o.applicant_count} applicant(s)</p>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={o.status} />
                <Link to={`/company/opportunities/${o.id}/applicants`} className="text-xs font-medium text-brand-600">View applicants</Link>
                {o.status === 'active' && (
                  <button className="text-xs font-medium text-amber-600" onClick={() => closeOpportunity(o.id)}>Close</button>
                )}
                <button className="text-xs font-medium text-red-600" onClick={() => setToDelete(o.id)}>Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={!!toDelete}
        title="Delete this opportunity?"
        description="This will permanently remove the opportunity and its applications."
        confirmLabel="Delete"
        onConfirm={deleteOpportunity}
        onCancel={() => setToDelete(null)}
      />
    </div>
  )
}
