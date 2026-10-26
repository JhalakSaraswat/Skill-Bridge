import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'

export default function ManageCompanies() {
  const [companies, setCompanies] = useState(null)
  const [search, setSearch] = useState('')

  const load = () => {
    const params = {}
    if (search) params.search = search
    api.get('/admin/companies', { params }).then(res => setCompanies(res.data))
  }
  useEffect(() => { load() }, [])

  const toggleVerify = async (company) => {
    await api.put(`/admin/companies/${company.id}/verify`, null, { params: { verified: !company.is_verified } })
    toast.success(company.is_verified ? 'Company unverified.' : 'Company verified.')
    load()
  }

  if (!companies) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <h1 className="page-title">Manage Companies</h1>

      <form onSubmit={e => { e.preventDefault(); load() }} className="flex gap-3">
        <input className="input-field max-w-xs" placeholder="Search companies…" value={search} onChange={e => setSearch(e.target.value)} />
        <button className="btn-secondary">Search</button>
      </form>

      {companies.length === 0 ? (
        <EmptyState title="No companies found" />
      ) : (
        <div className="space-y-3">
          {companies.map(c => (
            <div key={c.id} className="card flex flex-wrap items-center justify-between gap-4 p-5">
              <div>
                <p className="text-sm font-semibold text-gray-900">{c.company_name}</p>
                <p className="text-xs text-gray-500">{c.industry} · {c.headquarters_location}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className={`badge ${c.is_verified ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}`}>
                  {c.is_verified ? 'Verified' : 'Unverified'}
                </span>
                <button className="btn-secondary text-xs" onClick={() => toggleVerify(c)}>
                  {c.is_verified ? 'Unverify' : 'Verify'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
