import { useEffect, useMemo, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  Brain,
  CheckCircle2,
  ChevronRight,
  CircleDot,
  Layers3,
  RefreshCw,
  Target,
  TrendingUp,
  Users,
  XCircle,
} from 'lucide-react'

import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'


export default function FacultyDashboard() {
  const [dashboard, setDashboard] = useState(null)
  const [aiData, setAiData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [aiLoading, setAiLoading] = useState(true)
  const [error, setError] = useState('')
  const [aiError, setAiError] = useState('')

  const loadDashboard = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('/faculty/dashboard')
      setDashboard(response.data)
    } catch (err) {
      console.error('Faculty dashboard error:', err)

      setError(
        err?.response?.data?.detail ||
        'Unable to load faculty dashboard.'
      )
    } finally {
      setLoading(false)
    }
  }

  const loadAIInsights = async () => {
    try {
      setAiLoading(true)
      setAiError('')

      const response = await api.get('/faculty/ai-insights')
      setAiData(response.data)
    } catch (err) {
      console.error('Faculty AI insights error:', err)

      setAiError(
        err?.response?.data?.detail ||
        'Unable to load Faculty AI insights.'
      )
    } finally {
      setAiLoading(false)
    }
  }

  const loadAll = async () => {
    await Promise.all([
      loadDashboard(),
      loadAIInsights(),
    ])

    setLoading(false)
  }

  useEffect(() => {
    loadAll()
  }, [])

  const readinessCards = useMemo(() => {
    if (!aiData) {
      return []
    }

    return [
      {
        label: 'Placement Ready',
        value: aiData.placement_ready_percentage ?? 0,
        icon: CheckCircle2,
        description: 'Students currently showing strong readiness.',
      },
      {
        label: 'Near Ready',
        value: aiData.near_ready_percentage ?? 0,
        icon: TrendingUp,
        description: 'Students close to placement readiness.',
      },
      {
        label: 'Trainable',
        value: aiData.trainable_percentage ?? 0,
        icon: Target,
        description: 'Students who can improve with targeted training.',
      },
      {
        label: 'Needs Intervention',
        value: aiData.intervention_needed_percentage ?? 0,
        icon: AlertTriangle,
        description: 'Students requiring stronger intervention.',
      },
    ]
  }, [aiData])

  if (loading && !dashboard) {
    return <LoadingSpinner />
  }

  return (
    <div className="space-y-6">

      {/* ================================================== */}
      {/* HEADER */}
      {/* ================================================== */}

      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">

        <div>
          <div className="mb-2 flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-700">
              <Brain className="h-3.5 w-3.5" />
              AI-Powered Faculty Intelligence
            </span>
          </div>

          <h1 className="page-title">
            Faculty Dashboard
          </h1>

          <p className="page-sub">
            Cohort-level intelligence, skill gaps, student clusters
            and AI-assisted intervention recommendations.
          </p>
        </div>

        <button
          onClick={loadAll}
          disabled={loading || aiLoading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 shadow-sm transition hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <RefreshCw
            className={`h-4 w-4 ${
              loading || aiLoading
                ? 'animate-spin'
                : ''
            }`}
          />
          Refresh AI Analysis
        </button>

      </div>


      {/* ================================================== */}
      {/* ERROR STATES */}
      {/* ================================================== */}

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <div className="flex items-start gap-3">
            <XCircle className="mt-0.5 h-5 w-5 shrink-0" />

            <div>
              <p className="font-semibold">
                Faculty dashboard unavailable
              </p>

              <p className="mt-1">
                {error}
              </p>
            </div>
          </div>
        </div>
      )}

      {aiError && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <div className="flex items-start gap-3">
            <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0" />

            <div>
              <p className="font-semibold">
                Faculty AI analysis unavailable
              </p>

              <p className="mt-1">
                {aiError}
              </p>

              <p className="mt-2 text-xs text-amber-700">
                The existing faculty analytics can still be used.
              </p>
            </div>
          </div>
        </div>
      )}


      {/* ================================================== */}
      {/* AI COHORT OVERVIEW */}
      {/* ================================================== */}

      <section className="space-y-4">

        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-gray-900">
              AI Cohort Overview
            </h2>

            <p className="text-sm text-gray-500">
              Overall student readiness calculated from available
              profile, skill and opportunity evidence.
            </p>
          </div>

          {aiData && (
            <div className="hidden items-center gap-2 text-xs text-gray-500 sm:flex">
              <CircleDot className="h-3.5 w-3.5 text-teal-500" />
              {aiData.prediction_source || 'AI analysis'}
            </div>
          )}
        </div>


        {aiLoading ? (
          <div className="card flex min-h-[180px] items-center justify-center p-6">
            <div className="text-center">
              <RefreshCw className="mx-auto h-6 w-6 animate-spin text-brand-600" />

              <p className="mt-3 text-sm font-medium text-gray-700">
                Running AI cohort analysis...
              </p>

              <p className="mt-1 text-xs text-gray-400">
                Evaluating readiness, skill gaps and student clusters.
              </p>
            </div>
          </div>
        ) : aiData ? (
          <>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

              <ReadinessCard
                label="Overall Readiness"
                value={aiData.cohort_readiness}
                suffix="%"
                icon={Activity}
                featured
              />

              {readinessCards.map((item) => (
                <ReadinessCard
                  key={item.label}
                  label={item.label}
                  value={item.value}
                  suffix="%"
                  icon={item.icon}
                  description={item.description}
                />
              ))}

            </div>

            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">

              <MetricCard
                label="Students Analyzed"
                value={aiData.student_count ?? 0}
                icon={Users}
              />

              <MetricCard
                label="Active Opportunities"
                value={aiData.active_opportunity_count ?? 0}
                icon={Target}
              />

              <MetricCard
                label="AI Student Clusters"
                value={aiData.clusters?.length ?? 0}
                icon={Layers3}
              />

            </div>
          </>
        ) : null}

      </section>


      {/* ================================================== */}
      {/* SIX MODEL INTELLIGENCE */}
      {/* ================================================== */}

      {aiData && (
        <section className="space-y-4">

          <div>
            <h2 className="text-lg font-bold text-gray-900">
              Six-Model AI Intelligence
            </h2>

            <p className="text-sm text-gray-500">
              The models are used as an intelligence layer rather
              than displaying isolated prediction numbers.
            </p>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">

            <ModelCard
              name="Linear Regression"
              purpose="Readiness / performance estimation"
              available={
                aiData.model_summary?.availability?.linear_regression
              }
            />

            <ModelCard
              name="Logistic Regression"
              purpose="Suitability / probability classification"
              available={
                aiData.model_summary?.availability?.logistic_regression
              }
            />

            <ModelCard
              name="KNN"
              purpose="Similar student profile analysis"
              available={
                aiData.model_summary?.availability?.knn
              }
            />

            <ModelCard
              name="Decision Tree"
              purpose="Explainable decision patterns"
              available={
                aiData.model_summary?.availability?.decision_tree
              }
            />

            <ModelCard
              name="Random Forest"
              purpose="Robust readiness / classification"
              available={
                aiData.model_summary?.availability?.random_forest
              }
            />

            <ModelCard
              name="K-Means"
              purpose="Student skill-profile segmentation"
              available={
                aiData.model_summary?.availability?.kmeans
              }
            />

          </div>

        </section>
      )}


      {/* ================================================== */}
      {/* STUDENT CLUSTERS */}
      {/* ================================================== */}

      {aiData && (
        <section className="space-y-4">

          <div>
            <h2 className="text-lg font-bold text-gray-900">
              Student Skill Clusters
            </h2>

            <p className="text-sm text-gray-500">
              K-Means segmentation helps faculty target different
              student groups instead of giving the same intervention
              to everyone.
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">

            {aiData.clusters?.length > 0 ? (
              aiData.clusters.map((cluster) => (
                <ClusterCard
                  key={cluster.cluster_id}
                  cluster={cluster}
                />
              ))
            ) : (
              <EmptyCard
                title="No clusters available"
                description="K-Means cluster information is not available yet."
              />
            )}

          </div>

        </section>
      )}


      {/* ================================================== */}
      {/* PRIORITY SKILL GAPS */}
      {/* ================================================== */}

      {aiData && (
        <section className="space-y-4">

          <div>
            <h2 className="text-lg font-bold text-gray-900">
              Priority Skill Gaps
            </h2>

            <p className="text-sm text-gray-500">
              Skill gaps are combined with industry demand to
              prioritize faculty intervention.
            </p>
          </div>

          <div className="card overflow-hidden">

            {aiData.priority_skill_gaps?.length > 0 ? (
              <div className="overflow-x-auto">

                <table className="w-full min-w-[700px]">

                  <thead>
                    <tr className="border-b border-gray-100 bg-gray-50/70">

                      <th className="px-5 py-3 text-left text-[11px] font-bold uppercase tracking-wide text-gray-500">
                        Skill
                      </th>

                      <th className="px-5 py-3 text-left text-[11px] font-bold uppercase tracking-wide text-gray-500">
                        Cohort Gap
                      </th>

                      <th className="px-5 py-3 text-left text-[11px] font-bold uppercase tracking-wide text-gray-500">
                        Industry Demand
                      </th>

                      <th className="px-5 py-3 text-left text-[11px] font-bold uppercase tracking-wide text-gray-500">
                        Priority
                      </th>

                    </tr>
                  </thead>

                  <tbody>

                    {aiData.priority_skill_gaps.map(
                      (item, index) => (
                        <tr
                          key={`${item.skill}-${index}`}
                          className="border-b border-gray-100 last:border-0"
                        >

                          <td className="px-5 py-4">
                            <div className="font-semibold text-gray-800">
                              {item.skill}
                            </div>
                          </td>

                          <td className="px-5 py-4">
                            <PriorityBar
                              value={item.skill_gap}
                              max={100}
                            />
                          </td>

                          <td className="px-5 py-4">
                            <PriorityBar
                              value={item.industry_demand}
                              max={100}
                            />
                          </td>

                          <td className="px-5 py-4">
                            <span
                              className={`inline-flex rounded-full px-2.5 py-1 text-xs font-bold ${getPriorityClass(
                                item.priority_score
                              )}`}
                            >
                              {formatNumber(
                                item.priority_score
                              )}
                            </span>
                          </td>

                        </tr>
                      )
                    )}

                  </tbody>

                </table>

              </div>
            ) : (
              <EmptyCard
                title="No priority skill gaps"
                description="There is not enough skill-gap data to generate priorities."
              />
            )}

          </div>

        </section>
      )}


      {/* ================================================== */}
      {/* AI INTERVENTIONS */}
      {/* ================================================== */}

      {aiData && (
        <section className="space-y-4">

          <div>
            <h2 className="text-lg font-bold text-gray-900">
              AI Recommended Interventions
            </h2>

            <p className="text-sm text-gray-500">
              Recommended academic actions based on cohort
              readiness, skill gaps and student clusters.
            </p>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">

            {aiData.interventions?.length > 0 ? (
              aiData.interventions.map(
                (intervention, index) => (
                  <InterventionCard
                    key={`${intervention.title}-${index}`}
                    intervention={intervention}
                  />
                )
              )
            ) : (
              <EmptyCard
                title="No interventions generated"
                description="Current cohort data does not require a specific intervention."
              />
            )}

          </div>

        </section>
      )}


      {/* ================================================== */}
      {/* EXISTING ANALYTICS */}
      {/* ================================================== */}

      {dashboard && (
        <section className="space-y-4">

          <div>
            <h2 className="text-lg font-bold text-gray-900">
              Existing Faculty Analytics
            </h2>

            <p className="text-sm text-gray-500">
              Your existing department-level analytics remain
              available alongside the AI intelligence layer.
            </p>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">

            <ChartCard
              title="Department skill readiness (avg proficiency)"
              data={dashboard.department_skill_readiness}
            />

            <ChartCard
              title="High-demand industry skills"
              data={dashboard.high_demand_skills}
            />

            <ChartCard
              title="Student skill gap summary"
              data={dashboard.student_skill_gap_summary}
            />

            <ChartCard
              title="Assessment performance summary"
              data={dashboard.assessment_performance_summary}
            />

          </div>


          <div className="card p-5">

            <h3 className="text-sm font-semibold text-gray-800">
              Average industry feedback ratings
            </h3>

            <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">

              {Object.entries(
                dashboard.average_feedback_ratings || {}
              ).map(([key, value]) => (
                <div
                  key={key}
                  className="rounded-lg bg-gray-50 p-3 text-center"
                >

                  <p className="text-lg font-bold text-brand-600">
                    {value}/5
                  </p>

                  <p className="text-[11px] capitalize text-gray-500">
                    {key.replace(/_/g, ' ')}
                  </p>

                </div>
              ))}

            </div>

          </div>

        </section>
      )}


      {/* ================================================== */}
      {/* AI DECISION LOOP */}
      {/* ================================================== */}

      <div className="rounded-2xl border border-teal-100 bg-gradient-to-r from-teal-50 to-white p-5">

        <div className="flex items-start gap-4">

          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-teal-100">
            <Brain className="h-5 w-5 text-teal-700" />
          </div>

          <div>

            <h3 className="font-bold text-gray-900">
              Faculty AI Decision Support
            </h3>

            <p className="mt-1 text-sm leading-6 text-gray-600">
              SkillBridge analyzes student evidence, identifies
              readiness and skill gaps, segments students into
              meaningful groups, and recommends targeted
              interventions.
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-2 text-xs font-semibold text-teal-700">

              <span className="rounded-full bg-white px-3 py-1.5">
                Analyze
              </span>

              <ChevronRight className="h-3.5 w-3.5" />

              <span className="rounded-full bg-white px-3 py-1.5">
                Detect Gaps
              </span>

              <ChevronRight className="h-3.5 w-3.5" />

              <span className="rounded-full bg-white px-3 py-1.5">
                Segment
              </span>

              <ChevronRight className="h-3.5 w-3.5" />

              <span className="rounded-full bg-white px-3 py-1.5">
                Recommend
              </span>

              <ChevronRight className="h-3.5 w-3.5" />

              <span className="rounded-full bg-white px-3 py-1.5">
                Reassess
              </span>

            </div>

          </div>

        </div>

      </div>

    </div>
  )
}


/* ============================================================
   READINESS CARD
============================================================ */

function ReadinessCard({
  label,
  value,
  suffix = '',
  icon: Icon,
  description,
  featured = false,
}) {
  return (
    <div
      className={`card p-5 ${
        featured
          ? 'border-brand-200 bg-gradient-to-br from-brand-50 to-white'
          : ''
      }`}
    >

      <div className="flex items-start justify-between gap-3">

        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
            {label}
          </p>

          <p className="mt-2 text-3xl font-extrabold text-gray-900">
            {formatNumber(value)}
            {suffix}
          </p>

          {description && (
            <p className="mt-2 text-xs leading-5 text-gray-500">
              {description}
            </p>
          )}
        </div>

        <div
          className={`flex h-10 w-10 items-center justify-center rounded-xl ${
            featured
              ? 'bg-brand-100 text-brand-700'
              : 'bg-gray-100 text-gray-600'
          }`}
        >
          <Icon className="h-5 w-5" />
        </div>

      </div>

    </div>
  )
}


/* ============================================================
   METRIC CARD
============================================================ */

function MetricCard({
  label,
  value,
  icon: Icon,
}) {
  return (
    <div className="card p-5">

      <div className="flex items-center justify-between">

        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
            {label}
          </p>

          <p className="mt-2 text-2xl font-extrabold text-gray-900">
            {formatNumber(value)}
          </p>
        </div>

        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gray-100 text-gray-600">
          <Icon className="h-5 w-5" />
        </div>

      </div>

    </div>
  )
}


/* ============================================================
   MODEL CARD
============================================================ */

function ModelCard({
  name,
  purpose,
  available,
}) {
  const isAvailable = Boolean(available)

  return (
    <div className="card p-4">

      <div className="flex items-start justify-between gap-3">

        <div>

          <h3 className="text-sm font-bold text-gray-900">
            {name}
          </h3>

          <p className="mt-1 text-xs leading-5 text-gray-500">
            {purpose}
          </p>

        </div>

        <span
          className={`inline-flex shrink-0 rounded-full px-2 py-1 text-[10px] font-bold ${
            isAvailable
              ? 'bg-emerald-50 text-emerald-700'
              : 'bg-gray-100 text-gray-500'
          }`}
        >
          {isAvailable ? 'Available' : 'Unavailable'}
        </span>

      </div>

    </div>
  )
}


/* ============================================================
   CLUSTER CARD
============================================================ */

function ClusterCard({
  cluster,
}) {
  return (
    <div className="card p-5">

      <div className="flex items-start justify-between gap-4">

        <div>

          <p className="text-[11px] font-bold uppercase tracking-wide text-gray-400">
            Cluster {cluster.cluster_id}
          </p>

          <h3 className="mt-1 text-base font-bold text-gray-900">
            {cluster.cluster_name}
          </h3>

        </div>

        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-50 text-brand-600">
          <Users className="h-5 w-5" />
        </div>

      </div>

      <div className="mt-5 flex items-end justify-between">

        <div>
          <p className="text-2xl font-extrabold text-gray-900">
            {formatNumber(cluster.student_count)}
          </p>

          <p className="text-xs text-gray-500">
            students
          </p>
        </div>

        <div className="text-right">
          <p className="text-lg font-bold text-brand-600">
            {formatNumber(cluster.percentage)}%
          </p>

          <p className="text-xs text-gray-500">
            of cohort
          </p>
        </div>

      </div>

      <div className="mt-4 h-2 overflow-hidden rounded-full bg-gray-100">

        <div
          className="h-full rounded-full bg-brand-500"
          style={{
            width: `${Math.min(
              100,
              Math.max(
                0,
                Number(cluster.percentage || 0)
              )
            )}%`,
          }}
        />

      </div>

    </div>
  )
}


/* ============================================================
   INTERVENTION CARD
============================================================ */

function InterventionCard({
  intervention,
}) {
  const priority = String(
    intervention.priority || 'medium'
  ).toLowerCase()

  return (
    <div className="card p-5">

      <div className="flex items-start gap-4">

        <div
          className={`mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${
            priority === 'critical'
              ? 'bg-red-100 text-red-700'
              : priority === 'high'
                ? 'bg-amber-100 text-amber-700'
                : priority === 'medium'
                  ? 'bg-blue-100 text-blue-700'
                  : 'bg-gray-100 text-gray-600'
          }`}
        >
          <AlertTriangle className="h-5 w-5" />
        </div>

        <div className="min-w-0 flex-1">

          <div className="flex flex-wrap items-center gap-2">

            <h3 className="text-sm font-bold text-gray-900">
              {intervention.title}
            </h3>

            <span
              className={`rounded-full px-2 py-1 text-[10px] font-bold uppercase ${
                priority === 'critical'
                  ? 'bg-red-50 text-red-700'
                  : priority === 'high'
                    ? 'bg-amber-50 text-amber-700'
                    : priority === 'medium'
                      ? 'bg-blue-50 text-blue-700'
                      : 'bg-gray-100 text-gray-600'
              }`}
            >
              {priority}
            </span>

          </div>

          <p className="mt-2 text-sm leading-6 text-gray-600">
            {intervention.reason}
          </p>

          <div className="mt-3 rounded-lg bg-gray-50 p-3">

            <p className="text-[10px] font-bold uppercase tracking-wide text-gray-400">
              Recommended Action
            </p>

            <p className="mt-1 text-sm font-medium text-gray-800">
              {intervention.recommended_action}
            </p>

          </div>

        </div>

      </div>

    </div>
  )
}


/* ============================================================
   PRIORITY BAR
============================================================ */

function PriorityBar({
  value,
  max = 100,
}) {
  const numericValue = Number(value || 0)

  const percentage = Math.min(
    100,
    Math.max(
      0,
      (numericValue / max) * 100
    )
  )

  return (
    <div className="flex min-w-[150px] items-center gap-3">

      <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">

        <div
          className="h-full rounded-full bg-brand-500"
          style={{
            width: `${percentage}%`,
          }}
        />

      </div>

      <span className="w-12 text-right text-xs font-semibold text-gray-700">
        {formatNumber(numericValue)}
      </span>

    </div>
  )
}


/* ============================================================
   EXISTING CHART CARD
============================================================ */

function ChartCard({
  title,
  data,
}) {
  return (
    <div className="card p-5">

      <h3 className="text-sm font-semibold text-gray-800">
        {title}
      </h3>

      {!data || data.length === 0 ? (
        <p className="mt-6 text-sm text-gray-400">
          Not enough data yet.
        </p>
      ) : (
        <div className="mt-4 space-y-3">

          {data.slice(0, 8).map(
            (item, index) => (
              <div
                key={`${item.label}-${index}`}
                className="flex items-center gap-3"
              >

                <div className="w-32 shrink-0 truncate text-xs font-medium text-gray-600">
                  {item.label}
                </div>

                <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">

                  <div
                    className="h-full rounded-full bg-brand-500"
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(
                          0,
                          Number(item.value || 0)
                        )
                      )}%`,
                    }}
                  />

                </div>

                <div className="w-12 text-right text-xs font-bold text-gray-700">
                  {formatNumber(item.value)}
                </div>

              </div>
            )
          )}

        </div>
      )}

    </div>
  )
}


/* ============================================================
   EMPTY CARD
============================================================ */

function EmptyCard({
  title,
  description,
}) {
  return (
    <div className="card p-6">

      <div className="flex items-start gap-3">

        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gray-100 text-gray-500">
          <CircleDot className="h-4 w-4" />
        </div>

        <div>

          <p className="text-sm font-semibold text-gray-800">
            {title}
          </p>

          <p className="mt-1 text-xs leading-5 text-gray-500">
            {description}
          </p>

        </div>

      </div>

    </div>
  )
}


/* ============================================================
   HELPERS
============================================================ */

function formatNumber(value) {
  const number = Number(value)

  if (!Number.isFinite(number)) {
    return '0'
  }

  return Number.isInteger(number)
    ? number
    : number.toFixed(2)
}


function getPriorityClass(value) {
  const number = Number(value)

  if (number >= 70) {
    return 'bg-red-50 text-red-700'
  }

  if (number >= 50) {
    return 'bg-amber-50 text-amber-700'
  }

  if (number >= 30) {
    return 'bg-blue-50 text-blue-700'
  }

  return 'bg-emerald-50 text-emerald-700'
}