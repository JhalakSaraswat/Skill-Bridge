import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import StatCard from '../../components/StatCard'
import { Briefcase, Users, ListChecks, BadgeCheck } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CompanyDashboard() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/company/me/dashboard').then(res => setData(res.data))
  }, [])

  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="page-title">{data.company_name}</h1>
          <p className="page-sub">Company dashboard</p>
        </div>
        <span className={`badge ${data.is_verified ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}`}>
          {data.is_verified ? 'Verified' : 'Pending verification'}
        </span>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Briefcase} label="Active opportunities" value={data.active_opportunities} />
        <StatCard icon={Users} tone="teal" label="Total applicants" value={data.total_applicants} />
        <StatCard icon={ListChecks} tone="amber" label="Shortlisted" value={data.shortlisted_candidates} />
        <StatCard icon={BadgeCheck} tone="violet" label="Selected" value={data.selected_candidates} />
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Top required skills across your opportunities</h3>
        {data.top_required_skills.length === 0 ? (
          <p className="mt-4 text-sm text-gray-400">Post an opportunity to see this chart.</p>
        ) : (
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.top_required_skills}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="value" fill="#1fae87" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  )
}

