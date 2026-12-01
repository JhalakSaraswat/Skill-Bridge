import { useEffect, useMemo, useState } from 'react'
import {
  AlertTriangle,
  BarChart3,
  Brain,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  Gauge,
  Layers3,
  Target,
  TrendingUp,
} from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'

const MODEL_LABELS = {
  logistic_regression: 'Logistic Regression',
  knn: 'KNN',
  decision_tree: 'Decision Tree',
  random_forest: 'Random Forest',
  linear_regression: 'Linear Regression',
  kmeans: 'K-Means',
}

function formatPercent(value, digits = 1) {
  const number = Number(value)

  if (!Number.isFinite(number)) {
    return '—'
  }

  return `${number.toFixed(digits)}%`
}

function getSourceLabel(source) {
  return source === 'synthetic_demo'
    ? 'Synthetic demo model'
    : source === 'real'
      ? 'Real trained model'
      : source || 'ML model'
}

function getSourceClasses(source) {
  return source === 'synthetic_demo'
    ? 'border-amber-200 bg-amber-50 text-amber-800'
    : 'border-emerald-200 bg-emerald-50 text-emerald-800'
}

function getConfidenceClasses(confidence) {
  const value = String(confidence || '').toLowerCase()

  if (value === 'high') {
    return 'bg-emerald-50 text-emerald-700'
  }

  if (value === 'medium') {
    return 'bg-amber-50 text-amber-700'
  }

  return 'bg-slate-100 text-slate-600'
}

function ModelBadge({ model }) {
  return (
    <span className="rounded-full border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-semibold text-slate-600">
      {MODEL_LABELS[model] || model}
    </span>
  )
}

function ModelVote({ name, result }) {
  const positive =
    result?.prediction === 1 ||
    result?.prediction === 'positive' ||
    result?.label === 'positive'

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-xs font-semibold text-slate-700">
          {MODEL_LABELS[name] || name}
        </p>

        <span
          className={`rounded-full px-2 py-1 text-[10px] font-bold ${
            positive
              ? 'bg-emerald-100 text-emerald-700'
              : 'bg-slate-200 text-slate-600'
          }`}
        >
          {positive ? 'Positive' : 'Negative'}
        </span>
      </div>

      {result?.probability !== undefined && (
        <p className="mt-2 text-xs text-slate-500">
          Probability:{' '}
          <span className="font-semibold text-slate-700">
            {formatPercent(Number(result.probability) * 100)}
          </span>
        </p>
      )}
    </div>
  )
}

function RecommendationCard({ recommendation, onComplete }) {
  const [expanded, setExpanded] = useState(false)

  const classification =
    recommendation?.classification || {}

  const models =
    classification?.models || {}

  const skillAnalysis =
    recommendation?.skill_analysis || {}

  const explanation =
    recommendation?.explanation || {}

  const matchScore =
    recommendation?.match_score ??
    explanation?.estimated_match_score

  const source =
    recommendation?.prediction_source ||
    recommendation?.dataset_type ||
    'unknown'

  const positiveVotes =
    classification?.vote_summary?.positive ??
    classification?.positive_votes ??
    0

  const negativeVotes =
    classification?.vote_summary?.negative ??
    classification?.negative_votes ??
    0

  const confidence =
    recommendation?.confidence ||
    classification?.confidence ||
    'unknown'

  const gaps = Array.isArray(skillAnalysis?.missing_skills)
    ? skillAnalysis.missing_skills
    : Array.isArray(skillAnalysis?.skill_gaps)
      ? skillAnalysis.skill_gaps
      : []

  const strengths = Array.isArray(explanation?.strengths)
    ? explanation.strengths
    : []

  const reasons = Array.isArray(explanation?.reasons)
    ? explanation.reasons
    : []

  return (
    <article className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div className="p-5">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`rounded-full border px-2.5 py-1 text-[10px] font-bold uppercase tracking-wide ${getSourceClasses(source)}`}
              >
                {getSourceLabel(source)}
              </span>

              {recommendation?.not_for_real_selection && (
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[10px] font-bold text-slate-600">
                  Personalization only
                </span>
              )}
            </div>

            <h2 className="mt-3 text-lg font-bold text-slate-900">
              {recommendation?.opportunity_title ||
                recommendation?.title ||
                'Recommended opportunity'}
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              {recommendation?.company_name ||
                recommendation?.company ||
                'Opportunity'}
            </p>
          </div>

          <div className="flex shrink-0 items-center gap-3">
            <div className="rounded-2xl bg-indigo-50 px-4 py-3 text-center">
              <p className="text-[10px] font-bold uppercase tracking-wide text-indigo-500">
                ML match
              </p>
              <p className="mt-1 text-2xl font-black text-indigo-700">
                {formatPercent(matchScore)}
              </p>
            </div>

            {recommendation?.opportunity_id && (
              <a
                href={`/student/opportunities/${recommendation.opportunity_id}`}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                View
                <ExternalLink className="h-3.5 w-3.5" />
              </a>
            )}
          </div>
        </div>

        <div className="mt-5 grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl bg-slate-50 p-3">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Brain className="h-4 w-4 text-indigo-500" />
              Model vote
            </div>
            <p className="mt-1 text-sm font-bold text-slate-900">
              {positiveVotes} positive / {negativeVotes} negative
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-3">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Target className="h-4 w-4 text-teal-500" />
              Skill coverage
            </div>
            <p className="mt-1 text-sm font-bold text-slate-900">
              {formatPercent(skillAnalysis?.skill_coverage)}
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-3">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Gauge className="h-4 w-4 text-amber-500" />
              Confidence
            </div>
            <span
              className={`mt-1 inline-flex rounded-full px-2 py-1 text-xs font-bold capitalize ${getConfidenceClasses(confidence)}`}
            >
              {confidence}
            </span>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {strengths.slice(0, 3).map((strength, index) => (
            <span
              key={`strength-${index}`}
              className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700"
            >
              ✓ {typeof strength === 'string' ? strength : strength.skill || strength.name}
            </span>
          ))}

          {gaps.slice(0, 4).map((gap, index) => (
            <span
              key={`gap-${index}`}
              className="rounded-full bg-red-50 px-2.5 py-1 text-xs font-semibold text-red-700"
            >
              Gap: {typeof gap === 'string' ? gap : gap.skill || gap.name}
            </span>
          ))}
        </div>

        <button
          type="button"
          onClick={() => setExpanded((value) => !value)}
          className="mt-5 inline-flex items-center gap-2 text-xs font-bold text-indigo-600 hover:text-indigo-800"
        >
          {expanded ? 'Hide ML details' : 'Show ML details'}
          {expanded ? (
            <ChevronUp className="h-4 w-4" />
          ) : (
            <ChevronDown className="h-4 w-4" />
          )}
        </button>
      </div>

      {expanded && (
        <div className="border-t border-slate-200 bg-slate-50 p-5">
          <div className="grid gap-5 lg:grid-cols-2">
            <div>
              <div className="flex items-center gap-2">
                <Layers3 className="h-4 w-4 text-indigo-600" />
                <h3 className="text-sm font-bold text-slate-900">
                  Model decisions
                </h3>
              </div>

              <div className="mt-3 grid gap-2 sm:grid-cols-2">
                {Object.entries(models).map(([name, result]) => (
                  <ModelVote
                    key={name}
                    name={name}
                    result={result}
                  />
                ))}
              </div>
            </div>

            <div>
              <div className="flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-teal-600" />
                <h3 className="text-sm font-bold text-slate-900">
                  Why SkillBridge recommended this
                </h3>
              </div>

              {reasons.length > 0 ? (
                <ul className="mt-3 space-y-2">
                  {reasons.slice(0, 5).map((reason, index) => (
                    <li
                      key={index}
                      className="rounded-xl border border-slate-200 bg-white p-3 text-xs leading-5 text-slate-600"
                    >
                      {typeof reason === 'string'
                        ? reason
                        : reason.text ||
                          reason.reason ||
                          JSON.stringify(reason)}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-3 rounded-xl border border-slate-200 bg-white p-3 text-xs text-slate-500">
                  {explanation?.recommendation ||
                    'The recommendation is based on your current skills, opportunity requirements and ML predictions.'}
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {!recommendation?.is_completed && recommendation?.id && (
        <div className="flex justify-end border-t border-slate-100 bg-white px-5 py-3">
          <button
            type="button"
            onClick={() => onComplete(recommendation.id)}
            className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-semibold text-slate-500 hover:bg-slate-50 hover:text-teal-700"
          >
            <CheckCircle2 className="h-4 w-4" />
            Mark recommendation complete
          </button>
        </div>
      )}
    </article>
  )
}

export default function RecommendationsPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function load() {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('/students/me/recommendations')
      setData(response.data)
    } catch (err) {
      console.error(err)
      setError(
        err?.response?.data?.detail ||
          'Unable to load ML recommendations.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function complete(id) {
    try {
      await api.put(`/students/me/recommendations/${id}/complete`)
      toast.success('Marked as completed.')
      await load()
    } catch (err) {
      toast.error(
        err?.response?.data?.detail ||
          'Unable to update the recommendation.'
      )
    }
  }

  const recommendations = useMemo(() => {
    if (Array.isArray(data)) {
      return data
    }

    if (Array.isArray(data?.recommendations)) {
      return data.recommendations
    }

    if (Array.isArray(data?.items)) {
      return data.items
    }

    return []
  }, [data])

  const active = recommendations.filter(
    (recommendation) => !recommendation?.is_completed
  )

  const source =
    data?.prediction_source ||
    data?.dataset_type ||
    active[0]?.prediction_source ||
    'unknown'

  const warning =
    data?.warning ||
    data?.metadata?.warning ||
    (source === 'synthetic_demo'
      ? 'ML predictions currently use synthetic demonstration training data. Use these results for personalization and product demonstration, not real hiring or selection decisions.'
      : '')

  const modelCount = Object.keys(
    active[0]?.classification?.models || {}
  ).length

  const averageMatch = active.length
    ? active.reduce(
        (sum, item) =>
          sum +
          Number(
            item?.match_score ??
              item?.explanation?.estimated_match_score ??
              0
          ),
        0
      ) / active.length
    : 0

  if (loading) {
    return <LoadingSpinner />
  }

  if (error) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="page-title">ML Career Intelligence</h1>
          <p className="page-sub">
            Personalized opportunity recommendations generated from your current SkillBridge profile.
          </p>
        </div>

        <div className="rounded-2xl border border-red-200 bg-red-50 p-5">
          <p className="font-semibold text-red-900">
            Unable to load ML recommendations
          </p>
          <p className="mt-1 text-sm text-red-700">{error}</p>

          <button
            type="button"
            onClick={load}
            className="mt-4 rounded-xl bg-red-900 px-4 py-2 text-sm font-semibold text-white"
          >
            Try again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-3xl bg-slate-900 p-6 text-white shadow-sm md:p-8">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 rounded-full bg-indigo-500/15 px-3 py-1.5 text-xs font-bold text-indigo-200">
              <Brain className="h-4 w-4" />
              Six-model ML intelligence
            </div>

            <h1 className="mt-4 text-3xl font-black tracking-tight md:text-4xl">
              Recommendations built around your skill profile.
            </h1>

            <p className="mt-3 text-sm leading-6 text-slate-300 md:text-base">
              SkillBridge combines classification, regression, clustering and skill-gap analysis to prioritize opportunities and explain what you should improve next.
            </p>

            <div className="mt-5 flex flex-wrap gap-2">
              <span className="rounded-xl bg-white/10 px-3 py-2 text-xs font-semibold text-slate-200">
                {active.length} active recommendations
              </span>

              <span className="rounded-xl bg-white/10 px-3 py-2 text-xs font-semibold text-slate-200">
                {modelCount || 6} models available
              </span>

              <span className="rounded-xl bg-white/10 px-3 py-2 text-xs font-semibold text-slate-200">
                Avg. ML match {formatPercent(averageMatch)}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={load}
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-bold text-slate-900 hover:bg-slate-100"
          >
            <TrendingUp className="h-4 w-4" />
            Refresh intelligence
          </button>
        </div>
      </section>

      {warning && (
        <div className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />

          <div>
            <p className="font-bold">
              {source === 'synthetic_demo'
                ? 'Synthetic demo intelligence is active'
                : 'ML data notice'}
            </p>

            <p className="mt-1 leading-6">
              {warning}
            </p>
          </div>
        </div>
      )}

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
            <Target className="h-4 w-4 text-indigo-500" />
            Opportunities
          </div>
          <p className="mt-2 text-3xl font-black text-slate-900">
            {active.length}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            currently prioritized
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
            <Gauge className="h-4 w-4 text-teal-500" />
            Average match
          </div>
          <p className="mt-2 text-3xl font-black text-slate-900">
            {formatPercent(averageMatch)}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            ML-estimated fit
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
            <Brain className="h-4 w-4 text-indigo-500" />
            Models
          </div>
          <p className="mt-2 text-3xl font-black text-slate-900">
            {modelCount || 6}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            used by the intelligence pipeline
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
            <Layers3 className="h-4 w-4 text-amber-500" />
            Prediction source
          </div>
          <p className="mt-2 text-lg font-black text-slate-900">
            {source === 'synthetic_demo'
              ? 'Demo'
              : source === 'real'
                ? 'Real'
                : 'Auto'}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {getSourceLabel(source)}
          </p>
        </div>
      </section>

      {active.length === 0 ? (
        <EmptyState
          title="No open ML recommendations"
          description="Complete your profile, add skills, take assessments, and build project evidence to generate more personalized recommendations."
        />
      ) : (
        <section className="space-y-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900">
              Ranked opportunities
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Open a recommendation to see the model votes, skill gaps and explanation behind the ranking.
            </p>
          </div>

          {active.map((recommendation, index) => (
            <div key={recommendation.id || recommendation.opportunity_id || index}>
              <RecommendationCard
                recommendation={recommendation}
                onComplete={complete}
              />
            </div>
          ))}
        </section>
      )}

      <section className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
        <div className="flex items-start gap-3">
          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-teal-600" />

          <div>
            <h3 className="text-sm font-bold text-slate-900">
              How this fits into your SkillBridge roadmap
            </h3>
            <p className="mt-1 text-sm leading-6 text-slate-600">
              Your recommendations are one part of the larger loop: skill gap → assessment → concept mastery → ML opportunity prediction → personalized roadmap. As your profile and assessment evidence improve, the recommendations can be recalculated.
            </p>
          </div>
        </div>
      </section>
    </div>
  )
}
