import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function FacultyDashboard() {
  const [data, setData] = useState(null)

  useEffect(() => { api.get('/faculty/dashboard').then(res => setData(res.data)) }, [])
  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Faculty Dashboard</h1>
        <p className="page-sub">Read-only, anonymized, department-level analytics.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <ChartCard title="Department skill readiness (avg proficiency)" data={data.department_skill_readiness} color="#4a67d8" />
        <ChartCard title="High-demand industry skills" data={data.high_demand_skills} color="#1fae87" />
        <ChartCard title="Student skill gap summary" data={data.student_skill_gap_summary} color="#d97706" />
        <ChartCard title="Assessment performance summary" data={data.assessment_performance_summary} color="#8b5cf6" />
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-800">Average industry feedback ratings</h3>
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
          {Object.entries(data.average_feedback_ratings).map(([key, value]) => (
            <div key={key} className="rounded-lg bg-gray-50 p-3 text-center">
              <p className="text-lg font-bold text-brand-600">{value}/5</p>
              <p className="text-[11px] capitalize text-gray-500">{key.replace('_', ' ')}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function ChartCard({ title, data, color }) {
  return (
    <div className="card p-5">
      <h3 className="text-sm font-semibold text-gray-800">{title}</h3>
      {data.length === 0 ? (
        <p className="mt-6 text-sm text-gray-400">Not enough data yet.</p>
      ) : (
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={0} angle={-20} textAnchor="end" height={60} />
              <YAxis allowDecimals={true} />
              <Tooltip />
              <Bar dataKey="value" fill={color} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
