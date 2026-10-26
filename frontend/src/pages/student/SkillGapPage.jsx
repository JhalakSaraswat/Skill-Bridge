import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'

export default function SkillGapPage() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/students/me/skill-gap').then(res => setData(res.data.top_skill_gaps))
  }, [])

  if (!data) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Skill Gap Analysis</h1>
        <p className="page-sub">Skills most frequently missing or below the required level across active opportunities.</p>
      </div>

      {data.length === 0 ? (
        <EmptyState title="No skill gaps found" description="You're well matched against currently active opportunities." />
      ) : (
        <div className="card p-5">
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data} layout="vertical" margin={{ left: 24 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" allowDecimals={false} />
                <YAxis dataKey="skill" type="category" width={120} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="frequency" fill="#d97706" radius={[0, 6, 6, 0]} name="Opportunities requiring this" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  )
}
