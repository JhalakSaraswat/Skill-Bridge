import { useEffect, useMemo, useState } from 'react'
import {
  AlertTriangle,
  BarChart3,
  Brain,
  ChevronDown,
  ChevronUp,
  Gauge,
  Layers3,
  Target,
  TrendingUp,
} from 'lucide-react'
import api from '../api/axios'

const MODEL_LABELS = {
  logistic_regression: 'Logistic Regression',
  knn: 'KNN',
  decision_tree: 'Decision Tree',
  random_forest: 'Random Forest',
  linear_regression: 'Linear Regression',
  kmeans: 'K-Means',
}

function percent(value, digits = 1) {
  const n = Number(value)
  return Number.isFinite(n) ? `${n.toFixed(digits)}%` : '—'
}

function sourceLabel(source) {
  if (source === 'synthetic_demo') return 'Synthetic demo'
  if (source === 'real') return 'Real trained model'
  return source || 'Unknown'
}

function sourceClass(source) {
  return source === 'synthetic_demo'
    ? 'bg-amber-50 text-amber-700 border-amber-200'
    : 'bg-emerald-50 text-emerald-700 border-emerald-200'
}

function modelPositive(result) {
  return (
    result?.prediction === 1 ||
    result?.prediction === 'positive' ||
    result?.label === 'positive'
  )
}

function ModelVote({ name, result }) {
  const positive = modelPositive(result)

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-3">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-semibold text-slate-700">
          {MODEL_LABELS[name] || name}
        </span>

        <span
          className={`rounded-full px-2 py-1 text-[10px] font-bold ${
            positive
              ? 'bg-emerald-100 text-emerald-700'
              : 'bg-slate-100 text-slate-600'
          }`}
        >
          {positive ? 'Positive' : 'Negative'}
        </span>
      </div>

      {result?.probability !== undefined && (
        <p className="mt-2 text-[11px] text-slate-500">
          Probability:{' '}
          <span className="font-semibold text-slate-700">
            {percent(Number(result.probability) * 100)}
          </span>
        </p>
      )}
    </div>
  )
}

function Recommendation({ item }) {
  const [open, setOpen] = useState(false)

  const classification = item?.classification || {}
  const models = classification?.models || {}
  const skill = item?.skill_analysis || {}
  const explanation = item?.explanation || {}

  const score =
    item?.match_score ??
    explanation?.estimated_match_score

  const gaps = Array.isArray(skill?.missing_skills)
    ? skill.missing_skills
    : Array.isArray(skill?.skill_gaps)
      ? skill.skill_gaps
      : []

  const strengths = Array.isArray(explanation?.strengths)
    ? explanation.strengths
    : []

  const source =
    item?.prediction_source ||
    item?.dataset_type ||
    'unknown'

  const positiveVotes =
    classification?.vote_summary?.positive ??
    classification?.positive_votes ??
    0

  const negativeVotes =
    classification?.vote_summary?.negative ??
    classification?.negative_votes ??
    0

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`rounded-full border px-2.5 py-1 text-[10px] font-bold uppercase tracking-wide ${sourceClass(source)}`}
            >
              {sourceLabel(source)}
            </span>

            {item?.not_for_real_selection && (
              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[10px] font-bold text-slate-600">
                Personalization only
              </span>
            )}
          </div>

          <h3 className="mt-3 text-base font-bold text-slate-900">
            {item?.opportunity_title ||
              item?.title ||
              'Recommended opportunity'}
          </h3>

          <p className="mt-1 text-xs text-slate-400">
            {item?.company_name ||
              item?.company ||
              'Opportunity'}
          </p>
        </div>

        <div className="flex shrink-0 items-center gap-3">
          <div className="rounded-xl bg-indigo-500/10 px-3 py-2 text-right">
            <p className="text-[9px] font-bold uppercase tracking-wide text-indigo-300">
              ML match
            </p>
            <p className="text-xl font-black text-indigo-300">
              {percent(score)}
            </p>
          </div>

          <button
            type="button"
            onClick={() => setOpen((value) => !value)}
            className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs font-bold text-slate-300 hover:bg-slate-800"
          >
            {open ? 'Hide' : 'Details'}
            {open ? (
              <ChevronUp className="ml-1 inline h-3.5 w-3.5" />
            ) : (
              <ChevronDown className="ml-1 inline h-3.5 w-3.5" />
            )}
          </button>
        </div>
      </div>

      <div className="mt-4 grid gap-2 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-slate-100 p-3">
          <p className="text-[10px] font-medium text-slate-500">Model vote</p>
          <p className="mt-1 text-xs font-bold text-slate-900">
            {positiveVotes} positive / {negativeVotes} negative
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-100 p-3">
          <p className="text-[10px] font-medium text-slate-500">Skill coverage</p>
          <p className="mt-1 text-xs font-bold text-slate-900">
            {percent(skill?.skill_coverage)}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-100 p-3">
          <p className="text-[10px] font-medium text-slate-500">Missing skills</p>
          <p className="mt-1 text-xs font-bold text-slate-900">
            {gaps.length}
          </p>
        </div>
      </div>

      {(strengths.length > 0 || gaps.length > 0) && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {strengths.slice(0, 2).map((strength, index) => (
            <span
              key={`strength-${index}`}
              className="rounded-full bg-emerald-500/10 px-2 py-1 text-[10px] font-semibold text-emerald-300"
            >
              ✓ {typeof strength === 'string'
                ? strength
                : strength?.skill || strength?.name}
            </span>
          ))}

          {gaps.slice(0, 4).map((gap, index) => (
            <span
              key={`gap-${index}`}
              className="rounded-full bg-red-500/10 px-2 py-1 text-[10px] font-semibold text-red-300"
            >
              Gap: {typeof gap === 'string'
                ? gap
                : gap?.skill || gap?.name}
            </span>
          ))}
        </div>
      )}

      {open && (
        <div className="mt-4 border-t border-slate-200 pt-4">
          <div className="grid gap-4 xl:grid-cols-2">
            <div>
              <div className="mb-2 flex items-center gap-2">
                <Layers3 className="h-4 w-4 text-indigo-300" />
                <p className="text-xs font-bold text-slate-900">
                  Six-model decision
                </p>
              </div>

              <div className="grid gap-2 sm:grid-cols-2">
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
              <div className="mb-2 flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-teal-300" />
                <p className="text-xs font-bold text-slate-900">
                  Why this opportunity
                </p>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-100 p-3">
                <p className="text-xs leading-5 text-slate-700">
                  {explanation?.recommendation ||
                    explanation?.summary ||
                    'The recommendation combines your current skill profile, opportunity requirements and ML predictions.'}
                </p>
              </div>
            </div>
          </div>

          {item?.assessment_analysis && (
            <div className="mt-5">
              <div className="mb-2 flex items-center gap-2">
                <Brain className="h-4 w-4 text-emerald-500" />
                <p className="text-xs font-bold text-slate-900">
                  Assessment evidence
                </p>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-100 p-4">
                <div className="grid gap-3 sm:grid-cols-4">
                  <div>
                    <p className="text-[10px] font-medium text-slate-500">
                      Average assessment
                    </p>
                    <p className="mt-1 text-sm font-black text-slate-900">
                      {percent(item.assessment_analysis.average_assessment_score)}
                    </p>
                  </div>

                  <div>
                    <p className="text-[10px] font-medium text-slate-500">
                      Skills assessed
                    </p>
                    <p className="mt-1 text-sm font-black text-slate-900">
                      {item.assessment_analysis.scored_skill_count ?? 0}
                    </p>
                  </div>

                  <div>
                    <p className="text-[10px] font-medium text-slate-500">
                      Required skill match
                    </p>
                    <p className="mt-1 text-sm font-black text-slate-900">
                      {percent(item.assessment_analysis.assessment_skill_match)}
                    </p>
                  </div>

                  <div>
                    <p className="text-[10px] font-medium text-slate-500">
                      Weak / strong
                    </p>
                    <p className="mt-1 text-sm font-black text-slate-900">
                      {item.assessment_analysis.weak_assessment_skill_count ?? 0}
                      {' / '}
                      {item.assessment_analysis.strong_assessment_skill_count ?? 0}
                    </p>
                  </div>
                </div>

                {Array.isArray(item.assessment_analysis.assessed_skills) &&
                  item.assessment_analysis.assessed_skills.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {item.assessment_analysis.assessed_skills.slice(0, 6).map((skill, index) => (
                        <span
                          key={`assessment-${index}`}
                          className={`rounded-full px-2 py-1 text-[10px] font-semibold ${
                            skill.status === 'strong'
                              ? 'bg-emerald-100 text-emerald-700'
                              : skill.status === 'weak'
                                ? 'bg-red-100 text-red-700'
                                : 'bg-amber-100 text-amber-700'
                          }`}
                        >
                          ✓ {skill.skill}: {percent(skill.assessment_score)}
                        </span>
                      ))}
                    </div>
                  )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function MLIntelligencePanel() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function load() {
    try {
      setLoading(true)
      setError('')

      // This is the actual ML router endpoint.
      const response = await api.get(
        '/ml/student/me/recommendations'
      )

      setData(response.data)
    } catch (err) {
      console.error(err)

      setError(
        err?.response?.data?.detail ||
          'Unable to load ML opportunity intelligence.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const recommendations = useMemo(() => {
    if (Array.isArray(data)) return data

    if (Array.isArray(data?.recommendations)) {
      return data.recommendations
    }

    if (Array.isArray(data?.items)) {
      return data.items
    }

    return []
  }, [data])

  const active = recommendations.slice(0, 3)

  const source =
    data?.prediction_source ||
    data?.metadata?.prediction_source ||
    active[0]?.prediction_source ||
    'unknown'

  const modelNames = new Set()

  active.forEach((item) => {
    Object.keys(item?.classification?.models || {}).forEach(
      (name) => modelNames.add(name)
    )
  })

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
    return (
      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>ML Opportunity Intelligence</h2>
            <p>
              Running the six-model recommendation pipeline...
            </p>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-950 p-6 text-center">
          <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-slate-700 border-t-indigo-400" />
          <p className="mt-3 text-xs text-slate-500">
            Loading personalized predictions
          </p>
        </div>
      </section>
    )
  }

  if (error) {
    return (
      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>ML Opportunity Intelligence</h2>
            <p>
              The dashboard could not load the recommendation service.
            </p>
          </div>
        </div>

        <div className="rounded-2xl border border-red-500/20 bg-red-500/5 p-4">
          <div className="flex items-start gap-3">
            <AlertTriangle className="mt-0.5 h-5 w-5 text-red-400" />
            <div>
              <p className="text-xs font-bold text-red-300">
                ML service unavailable
              </p>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                {error}
              </p>

              <button
                type="button"
                onClick={load}
                className="mt-3 rounded-lg bg-indigo-500 px-3 py-2 text-[11px] font-bold text-white hover:bg-indigo-400"
              >
                Retry
              </button>
            </div>
          </div>
        </div>
      </section>
    )
  }

  return (
    <section className="panel">
      <div className="panel-title">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h2>ML Opportunity Intelligence</h2>

            <span
              className={`rounded-full border px-2 py-1 text-[9px] font-bold uppercase tracking-wide ${sourceClass(source)}`}
            >
              {sourceLabel(source)}
            </span>
          </div>

          <p>
            Six models analyze your profile and prioritize opportunities.
          </p>
        </div>

        <button
          type="button"
          onClick={load}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-[10px] font-bold text-slate-300 hover:bg-slate-800"
        >
          <TrendingUp className="h-3.5 w-3.5" />
          Refresh
        </button>
      </div>

      {data?.warning && (
        <div className="mb-4 flex items-start gap-2 rounded-xl border border-amber-500/20 bg-amber-500/5 p-3">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
          <p className="text-[10px] leading-5 text-amber-200/80">
            {data.warning}
          </p>
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-950/70 p-3">
          <div className="flex items-center gap-2 text-[10px] text-slate-500">
            <Target className="h-3.5 w-3.5 text-indigo-400" />
            Top opportunities
          </div>
          <p className="mt-1 text-xl font-black text-slate-100">
            {recommendations.length}
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/70 p-3">
          <div className="flex items-center gap-2 text-[10px] text-slate-500">
            <Gauge className="h-3.5 w-3.5 text-teal-400" />
            Avg. ML match
          </div>
          <p className="mt-1 text-xl font-black text-slate-100">
            {percent(averageMatch)}
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/70 p-3">
          <div className="flex items-center gap-2 text-[10px] text-slate-500">
            <Brain className="h-3.5 w-3.5 text-indigo-400" />
            Models active
          </div>
          <p className="mt-1 text-xl font-black text-slate-100">
            {modelNames.size || 6}
          </p>
        </div>
      </div>

      {active.length === 0 ? (
        <div className="mt-4 rounded-xl border border-dashed border-slate-800 bg-slate-950/50 p-5 text-center">
          <p className="text-xs font-semibold text-slate-300">
            No ML recommendations yet
          </p>
          <p className="mt-1 text-[11px] text-slate-500">
            Add more skills, complete assessments and improve your profile to make the recommendations more specific.
          </p>
        </div>
      ) : (
        <div className="mt-4 space-y-3">
          {active.map((item, index) => (
            <Recommendation
              key={item?.opportunity_id || item?.id || index}
              item={item}
            />
          ))}
        </div>
      )}

      <div className="mt-4 flex items-center gap-2 text-[10px] text-slate-500">
        <CheckCircleIcon />
        Recommendations are connected to the skill-gap and personalized-roadmap workflow.
      </div>
    </section>
  )
}

function CheckCircleIcon() {
  return (
    <span className="inline-flex h-4 w-4 items-center justify-center rounded-full bg-teal-500/10 text-teal-400">
      ✓
    </span>
  )
}
