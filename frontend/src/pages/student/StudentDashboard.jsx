import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import StatCard from '../../components/StatCard'
import { UserCheck, ListChecks, Sparkles } from 'lucide-react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import PrivacyBadge from '../../components/PrivacyBadge'
import { formatStatus } from '../../utils/formatters'

export default function StudentDashboard() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/students/me/dashboard').then(res => setData(res.data))
  }, [])

  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Welcome back, {data.full_name.split(' ')[0]}!</h1>
        <p className="page-sub">Here's where your profile and applications stand today.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={UserCheck} label="Profile completion" value={`${data.profile_completion_percentage}%`} />
        <StatCard icon={ListChecks} tone="teal" label="Skills tracked" value={`${data.total_skills} (${data.verified_skills} verified)`} />
        <StatCard icon={Sparkles} tone="amber" label="Open recommendations" value={data.recommendations_count} />
        <div className="card p-5">
          <p className="text-sm text-gray-500">Privacy mode</p>
          <div className="mt-2"><PrivacyBadge mode={data.profile_visibility} /></div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Your skill levels</h3>
          {data.skills_chart.length === 0 ? (
            <p className="mt-6 text-sm text-gray-400">Add some skills to see your chart here.</p>
          ) : (
            <div className="mt-4 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.skills_chart}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={0} angle={-20} textAnchor="end" height={60} />
                  <YAxis domain={[0, 5]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#4a67d8" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Application status</h3>
          {Object.keys(data.application_status_summary).length === 0 ? (
            <p className="mt-6 text-sm text-gray-400">You haven't applied to any opportunities yet.</p>
          ) : (
            <ul className="mt-4 space-y-2">
              {Object.entries(data.application_status_summary).map(([status, count]) => (
                <li key={status} className="flex items-center justify-between rounded-lg bg-gray-50 px-3 py-2 text-sm">
                  <span className="text-gray-600">{formatStatus(status)}</span>
                  <span className="font-semibold text-gray-900">{count}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Top skill gaps</h3>
          {data.top_skill_gaps.length === 0 ? (
            <p className="mt-3 text-sm text-gray-400">No major skill gaps detected right now — nice work!</p>
          ) : (
            <ul className="mt-3 flex flex-wrap gap-2">
              {data.top_skill_gaps.map(s => (
                <li key={s} className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700">{s}</li>
              ))}
            </ul>
          )}
          <Link to="/student/skill-gap" className="mt-4 inline-block text-sm font-medium text-brand-600">View full skill gap analysis →</Link>
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-800">Assessments</h3>
          <p className="mt-2 text-sm text-gray-600">
            {data.assessments_taken} attempt(s) submitted
            {data.average_assessment_score !== null && `, averaging ${data.average_assessment_score}%`}.
          </p>
          <p className="mt-2 text-sm text-gray-600">{data.recent_visible_feedback_count} piece(s) of visible industry feedback.</p>
          <div className="mt-4 flex gap-3">
            <Link to="/student/assessments" className="text-sm font-medium text-brand-600">Take an assessment →</Link>
            <Link to="/student/feedback" className="text-sm font-medium text-brand-600">View feedback →</Link>
          </div>
        </div>
      </div>
    </div>
  )
}

