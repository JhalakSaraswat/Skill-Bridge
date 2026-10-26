import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell, Legend } from 'recharts'
import StatCard from '../../components/StatCard'
import { GraduationCap, Building2, BadgeCheck, Briefcase, FileText } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

const PIE_COLORS = ['#4a67d8', '#1fae87', '#d97706', '#dc2626', '#8b5cf6', '#0ea5e9', '#64748b']

export default function AdminDashboard() {
  const [data, setData] = useState(null)

  useEffect(() => { api.get('/admin/dashboard').then(res => setData(res.data)) }, [])
  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <h1 className="page-title">Admin Dashboard</h1>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <StatCard icon={GraduationCap} label="Students" value={data.total_students} />
        <StatCard icon={Building2} tone="teal" label="Companies" value={data.total_companies} />
        <StatCard icon={BadgeCheck} tone="violet" label="Verified companies" value={data.verified_companies} />
        <StatCard icon={Briefcase} tone="amber" label="Opportunities" value={data.total_opportunities} />
        <StatCard icon={FileText} label="Applications" value={data.total_applications} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Most demanded skills</h3>
          <div className="mt-4 h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.most_demanded_skills} layout="vertical" margin={{ left: 24 }}>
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
          <h3 className="text-sm font-semibold text-gray-800">Opportunity type breakdown</h3>
          <div className="mt-4 h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data.opportunity_type_breakdown} dataKey="value" nameKey="label" cx="50%" cy="50%" outerRadius={90} label>
                  {data.opportunity_type_breakdown.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip /><Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Application status breakdown</h3>
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.application_status_breakdown}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="#1fae87" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}

