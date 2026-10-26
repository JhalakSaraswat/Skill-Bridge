import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import StatusBadge from '../../components/StatusBadge'
import ConfirmDialog from '../../components/ConfirmDialog'
import { formatDate } from '../../utils/formatters'

export default function MyApplications() {
  const [apps, setApps] = useState(null)
  const [toWithdraw, setToWithdraw] = useState(null)

  const load = () => api.get('/applications/me').then(res => setApps(res.data))
  useEffect(() => { load() }, [])

  const withdraw = async () => {
    try {
      await api.put(`/applications/${toWithdraw}/withdraw`)
      toast.success('Application withdrawn.')
      load()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Could not withdraw application.')
    } finally {
      setToWithdraw(null)
    }
  }

  if (!apps) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">My Applications</h1>
        <p className="page-sub">Track the status of every opportunity you've applied to.</p>
      </div>

      {apps.length === 0 ? (
        <EmptyState title="No applications yet" description="Browse opportunities and apply to get started." />
      ) : (
        <div className="space-y-3">
          {apps.map(a => (
            <div key={a.id} className="card flex flex-wrap items-center justify-between gap-4 p-5">
              <div>
                <p className="text-sm font-semibold text-gray-900">{a.opportunity_title}</p>
                <p className="text-xs text-gray-500">{a.company_name} · Applied {formatDate(a.applied_at)}</p>
              </div>
              <div className="flex items-center gap-4">
                <span className="text-sm font-semibold text-brand-700">{Math.round(a.match_score)}% match</span>
                <StatusBadge status={a.status} />
                {a.status === 'applied' && (
                  <button className="text-xs font-medium text-red-600" onClick={() => setToWithdraw(a.id)}>Withdraw</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={!!toWithdraw}
        title="Withdraw this application?"
        description="You won't be able to re-apply to the same opportunity automatically."
        confirmLabel="Withdraw"
        onConfirm={withdraw}
        onCancel={() => setToWithdraw(null)}
      />
    </div>
  )
}
