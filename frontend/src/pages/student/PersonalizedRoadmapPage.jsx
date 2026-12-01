import React, { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  BookOpen,
  Brain,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Code2,
  ExternalLink,
  FolderKanban,
  RefreshCw,
  Target,
  Trophy,
} from 'lucide-react'

import api from '../../api/axios'

function formatNumber(value, digits = 1) {
  const number = Number(value)

  if (Number.isNaN(number)) {
    return '0'
  }

  return number.toFixed(digits)
}

function getPriorityClasses(priority) {
  const value = String(priority || '').toLowerCase()

  if (value === 'high') {
    return 'bg-red-50 text-red-700 border-red-200'
  }

  if (value === 'medium') {
    return 'bg-amber-50 text-amber-700 border-amber-200'
  }

  if (value === 'low') {
    return 'bg-emerald-50 text-emerald-700 border-emerald-200'
  }

  return 'bg-slate-50 text-slate-600 border-slate-200'
}

function getPhaseClasses(status) {
  const value = String(status || '').toLowerCase()

  if (value === 'active') {
    return {
      wrapper: 'border-teal-300 bg-teal-50/40',
      badge: 'bg-teal-100 text-teal-700',
      number: 'bg-teal-600 text-white',
    }
  }

  if (value === 'next') {
    return {
      wrapper: 'border-blue-200 bg-blue-50/30',
      badge: 'bg-blue-100 text-blue-700',
      number: 'bg-blue-600 text-white',
    }
  }

  if (value === 'ready') {
    return {
      wrapper: 'border-emerald-200 bg-emerald-50/30',
      badge: 'bg-emerald-100 text-emerald-700',
      number: 'bg-emerald-600 text-white',
    }
  }

  return {
    wrapper: 'border-slate-200 bg-white',
    badge: 'bg-slate-100 text-slate-600',
    number: 'bg-slate-200 text-slate-700',
  }
}

function SectionTitle({ icon: Icon, title, subtitle }) {
  return (
    <div className="mb-4 flex items-start gap-3">
      <div className="rounded-xl bg-slate-100 p-2 text-slate-700">
        <Icon className="h-5 w-5" />
      </div>

      <div>
        <h3 className="font-semibold text-slate-900">
          {title}
        </h3>

        {subtitle && (
          <p className="mt-1 text-sm text-slate-500">
            {subtitle}
          </p>
        )}
      </div>
    </div>
  )
}

function getDisplayText(value, fallback = '') {
  if (typeof value === 'string' || typeof value === 'number') {
    return String(value)
  }

  if (value && typeof value === 'object') {
    const candidate =
      value.concept ??
      value.name ??
      value.title ??
      value.skill ??
      value.action ??
      value.description ??
      value.reason ??
      value.topic ??
      value.subtopic

    return candidate !== undefined
      ? getDisplayText(candidate, fallback)
      : fallback
  }

  return fallback
}

function getConceptLabel(concept) {
  if (typeof concept === 'string' || typeof concept === 'number') {
    return String(concept)
  }

  if (concept && typeof concept === 'object') {
    return (
      concept.concept ||
      concept.name ||
      concept.title ||
      concept.topic ||
      concept.skill ||
      concept.description ||
      'Concept'
    )
  }

  return 'Concept'
}

function getActionLabel(action) {
  if (typeof action === 'string' || typeof action === 'number') {
    return String(action)
  }

  if (action && typeof action === 'object') {
    return (
      action.action ||
      action.title ||
      action.description ||
      action.concept ||
      action.skill ||
      'Action'
    )
  }

  return 'Action'
}

function ConceptCard({ concept }) {
  const priority = concept?.priority || 'medium'

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h4 className="font-semibold text-slate-900">
              {getDisplayText(concept.concept, 'Concept')}
            </h4>

            <span
              className={`rounded-full border px-2.5 py-1 text-xs font-semibold ${getPriorityClasses(
                priority
              )}`}
            >
              {priority}
            </span>
          </div>

          <p className="mt-1 text-xs text-slate-500">
            {concept.topic || 'General'}
            {concept.subtopic
              ? ` • ${concept.subtopic}`
              : ''}
          </p>
        </div>

        <div className="text-right">
          <p className="text-xs text-slate-500">
            Mastery
          </p>

          <p className="text-lg font-bold text-slate-900">
            {formatNumber(concept.mastery, 0)}%
          </p>
        </div>
      </div>

      <div className="mt-4">
        <div className="mb-1 flex justify-between text-xs text-slate-500">
          <span>
            Current mastery
          </span>

          <span>
            Required {formatNumber(
              concept.required_mastery,
              0
            )}%
          </span>
        </div>

        <div className="h-2 overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-teal-500"
            style={{
              width: `${Math.min(
                100,
                Math.max(
                  0,
                  Number(concept.mastery || 0)
                )
              )}%`,
            }}
          />
        </div>
      </div>

      <div className="mt-3 flex flex-wrap gap-2 text-xs">
        <span className="rounded-lg bg-slate-50 px-2.5 py-1.5 text-slate-600">
          Gap: {formatNumber(concept.gap, 0)}%
        </span>

        <span className="rounded-lg bg-slate-50 px-2.5 py-1.5 text-slate-600">
          Attempts: {concept.attempts || 0}
        </span>

        {concept.needs_practice && (
          <span className="rounded-lg bg-orange-50 px-2.5 py-1.5 text-orange-700">
            Practice needed
          </span>
        )}
      </div>
    </div>
  )
}

function LearningResources({ resources }) {
  if (!Array.isArray(resources) || resources.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">
        No specific learning resource is mapped yet.
        Complete the diagnostic assessment so the roadmap
        can become more specific.
      </div>
    )
  }

  return (
    <div className="grid gap-3 md:grid-cols-2">
      {resources.map((resource, index) => {
        const hasUrl = Boolean(resource.url)

        const content = (
          <>
            <div className="rounded-xl bg-blue-50 p-2.5 text-blue-600">
              <BookOpen className="h-5 w-5" />
            </div>

            <div className="min-w-0 flex-1">
              <p className="font-semibold text-slate-900">
                {getDisplayText(resource.title, 'Resource')}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                {getDisplayText(resource.provider)}
              </p>
            </div>

            {hasUrl && (
              <ExternalLink className="h-4 w-4 text-slate-400" />
            )}
          </>
        )

        if (hasUrl) {
          return (
            <a
              key={index}
              href={resource.url}
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-3 rounded-xl border border-slate-200 bg-white p-4 transition hover:border-blue-300 hover:shadow-sm"
            >
              {content}
            </a>
          )
        }

        return (
          <div
            key={index}
            className="flex items-center gap-3 rounded-xl border border-slate-200 bg-white p-4"
          >
            {content}
          </div>
        )
      })}
    </div>
  )
}

function CodingPractice({ problems }) {
  if (!Array.isArray(problems) || problems.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">
        No coding practice is mapped for this stage yet.
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {problems.map((problem, index) => {
        const url = problem.url
          ? problem.url
          : problem.path
            ? `https://leetcode.com${problem.path}`
            : null

        const difficulty = String(
          problem.difficulty || ''
        ).toLowerCase()

        return (
          <div
            key={index}
            className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 md:flex-row md:items-center"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-slate-100 font-bold text-slate-700">
              {problem.id || '•'}
            </div>

            <div className="min-w-0 flex-1">
              <p className="font-semibold text-slate-900">
                {getDisplayText(problem.title, 'Problem')}
              </p>

              <div className="mt-1 flex flex-wrap gap-2 text-xs text-slate-500">
                <span>
                  {problem.platform || 'Coding Platform'}
                </span>

                {problem.concept && (
                  <span>
                    • {getDisplayText(problem.concept)}
                  </span>
                )}
              </div>
            </div>

            {problem.difficulty && (
              <span
                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  difficulty.includes('hard')
                    ? 'bg-red-50 text-red-700'
                    : difficulty.includes('medium')
                      ? 'bg-amber-50 text-amber-700'
                      : 'bg-emerald-50 text-emerald-700'
                }`}
              >
                {getDisplayText(problem.difficulty)}
              </span>
            )}

            {url && (
              <a
                href={url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-slate-900 px-3 py-2 text-xs font-semibold text-white hover:bg-slate-800"
              >
                Solve
                <ExternalLink className="h-3.5 w-3.5" />
              </a>
            )}
          </div>
        )
      })}
    </div>
  )
}

function SkillPhase({ phase, index }) {
  const [open, setOpen] = useState(
    phase.status === 'active' || index === 0
  )

  const styles = getPhaseClasses(phase.status)
  const skill = phase.skill || {}
  const learning = skill.learning || {}
  const concepts =
    Array.isArray(skill.concept_actions) && skill.concept_actions.length > 0
      ? skill.concept_actions
      : Array.isArray(learning.concepts)
        ? learning.concepts
        : []

  return (
    <div
      className={`rounded-3xl border ${styles.wrapper} overflow-hidden`}
    >
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="flex w-full items-start gap-4 p-5 text-left md:p-6"
      >
        <div
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-sm font-bold ${styles.number}`}
        >
          {phase.phase}
        </div>

        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-lg font-bold text-slate-900">
              {getDisplayText(phase.title, 'Roadmap phase')}
            </h2>

            <span
              className={`rounded-full px-2.5 py-1 text-xs font-semibold capitalize ${styles.badge}`}
            >
              {String(
                phase.status || 'future'
              ).replace('_', ' ')}
            </span>
          </div>

          <p className="mt-1 text-sm text-slate-600">
            {getDisplayText(phase.goal)}
          </p>

          {skill.skill && (
            <div className="mt-3 flex flex-wrap gap-2">
              <span className="rounded-lg bg-white/80 px-2.5 py-1.5 text-xs font-semibold text-slate-700">
                {getDisplayText(skill.skill, 'Skill')}
              </span>

              <span className="rounded-lg bg-white/80 px-2.5 py-1.5 text-xs text-slate-600">
                Current: {formatNumber(
                  skill.current_proficiency,
                  1
                )}/5
              </span>

              <span className="rounded-lg bg-white/80 px-2.5 py-1.5 text-xs text-slate-600">
                Required: {formatNumber(
                  skill.required_proficiency,
                  1
                )}/5
              </span>

              <span
                className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold ${getPriorityClasses(
                  phase.adaptive_priority_level ||
                    skill.priority?.level
                )}`}
              >
                Priority {formatNumber(
                  phase.adaptive_priority_score ??
                    skill.priority?.score,
                  2
                )}
              </span>
            </div>
          )}

          {phase.adaptive_priority_reasons && (
            <p className="mt-2 text-xs text-slate-500">
              Adaptive priority uses concept mastery, opportunity demand
              {phase.adaptive_priority_reasons.ml_gap_count > 0
                ? ` and ${phase.adaptive_priority_reasons.ml_gap_count} ML opportunity gap${phase.adaptive_priority_reasons.ml_gap_count === 1 ? '' : 's'}`
                : ''}
              {phase.adaptive_priority_reasons.assessment_score !== null
                ? `; assessment evidence ${formatNumber(phase.adaptive_priority_reasons.assessment_score, 0)}%`
                : ''}.
            </p>
          )}
        </div>

        <div className="shrink-0 text-slate-400">
          {open ? (
            <ChevronUp className="h-5 w-5" />
          ) : (
            <ChevronDown className="h-5 w-5" />
          )}
        </div>
      </button>

      {open && skill.skill && (
        <div className="border-t border-slate-200/70 bg-white/70 p-5 md:p-6">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-4">
              <p className="text-xs font-medium text-slate-500">
                Skill gap
              </p>

              <p className="mt-1 text-2xl font-bold text-slate-900">
                {formatNumber(skill.skill_gap, 2)}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                Opportunities affected:{' '}
                {skill.opportunities_affected || 0}
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4">
              <p className="text-xs font-medium text-slate-500">
                Assessment
              </p>

              <p className="mt-1 text-lg font-bold text-slate-900">
                {skill.assessment_state ===
                'available'
                  ? 'Available'
                  : 'Required'}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                {skill.assessment_state ===
                'available'
                  ? 'Concept evidence available'
                  : 'Diagnostic assessment needed'}
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4">
              <p className="text-xs font-medium text-slate-500">
                Roadmap action
              </p>

              <p className="mt-1 text-lg font-bold text-slate-900">
                {skill.status ===
                'concept_gaps_found'
                  ? 'Close concept gaps'
                  : 'Build skill evidence'}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                The next action changes with new evidence.
              </p>
            </div>
          </div>

          {concepts.length > 0 && (
            <div className="mt-6">
              <SectionTitle
                icon={Brain}
                title="Concept gaps"
                subtitle="The roadmap focuses on weak concepts instead of treating the whole skill as equally weak."
              />

              <div className="grid gap-3 md:grid-cols-2">
                {concepts.map((concept, conceptIndex) => (
                  <ConceptCard
                    key={conceptIndex}
                    concept={concept}
                  />
                ))}
              </div>
            </div>
          )}

          <div className="mt-6">
            <SectionTitle
              icon={BookOpen}
              title="What to learn"
              subtitle="Start with the concepts and resources selected for this skill."
            />

            {Array.isArray(learning.concepts) && learning.concepts.length > 0 && (
              <div className="mb-4 flex flex-wrap gap-2">
                {learning.concepts.map(
                  (concept, conceptIndex) => (
                    <span
                      key={conceptIndex}
                      className="rounded-lg bg-slate-100 px-3 py-2 text-sm text-slate-700"
                    >
                      {getConceptLabel(concept)}
                    </span>
                  )
                )}
              </div>
            )}

            <LearningResources
              resources={
                learning.learning_resources
              }
            />
          </div>

          <div className="mt-6">
            <SectionTitle
              icon={Code2}
              title="Coding practice"
              subtitle="Practice is selected according to the current learning stage."
            />

            <CodingPractice
              problems={
                Array.isArray(learning.coding_practice)
                  ? learning.coding_practice
                  : Array.isArray(learning.practice_problems)
                    ? learning.practice_problems
                    : []
              }
            />
          </div>

          {skill.project && (
            <div className="mt-6">
              <SectionTitle
                icon={FolderKanban}
                title="Project"
                subtitle="Convert the skill into practical evidence."
              />

              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <h4 className="font-bold text-slate-900">
                  {getDisplayText(skill.project.title, 'Project')}
                </h4>

                <p className="mt-2 text-sm leading-6 text-slate-600">
                  {getDisplayText(skill.project.description)}
                </p>
              </div>
            </div>
          )}

          {skill.assessment && (
            <div className="mt-6">
              <SectionTitle
                icon={Target}
                title="Assessment"
                subtitle="Use assessment evidence to update the roadmap."
              />

              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                  <div>
                    <h4 className="font-bold text-slate-900">
                      {getDisplayText(skill.assessment.title, 'Assessment')}
                    </h4>

                    <p className="mt-2 text-sm text-slate-600">
                      {getDisplayText(skill.assessment.reason)}
                    </p>
                  </div>

                  <Link
                    to="/student/assessments"
                    className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-800"
                  >
                    Open Assessments
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            </div>
          )}

          {skill.reassessment && (
            <div className="mt-6">
              <div className="flex items-start gap-3 rounded-2xl border border-teal-200 bg-teal-50 p-4">
                <RefreshCw className="mt-0.5 h-5 w-5 shrink-0 text-teal-700" />

                <div>
                  <h4 className="font-semibold text-teal-900">
                    Reassessment
                  </h4>

                  <p className="mt-1 text-sm text-teal-800">
                    {getDisplayText(skill.reassessment.action)}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {open && !skill.skill && phase.actions?.length > 0 && (
        <div className="border-t border-slate-200 bg-white p-5 md:p-6">
          <div className="space-y-3">
            {phase.actions.map((action, actionIndex) => (
              <div
                key={actionIndex}
                className="flex items-start gap-3"
              >
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-teal-600" />

                <span className="text-sm text-slate-700">
                  {getActionLabel(action)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function PersonalizedRoadmapPageContent() {
  const [roadmapData, setRoadmapData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refreshing, setRefreshing] = useState(false)
  const [mlData, setMlData] = useState(null)

  async function loadRoadmap(showRefreshState = false) {
    try {
      if (showRefreshState) {
        setRefreshing(true)
      } else {
        setLoading(true)
      }

      setError('')

      // IMPORTANT: the roadmap must never wait for the ML enhancement
      // request. If the ML endpoint is slow/unavailable, the actual
      // personalized roadmap should still render immediately.
      const roadmapResponse = await api.get(
        '/students/me/personalized-roadmap',
        { timeout: 15000 }
      )

      setRoadmapData(roadmapResponse.data)
      setLoading(false)
      setRefreshing(false)

      // ML is an optional enhancement layer. Fetch it after the roadmap
      // has rendered and give it its own short timeout.
      try {
        const mlResponse = await api.get(
          '/ml/student/me/recommendations',
          { timeout: 8000 }
        )
        setMlData(mlResponse.data)
      } catch (mlError) {
        console.warn(
          'ML recommendations unavailable; roadmap will continue without ML enhancement.',
          mlError
        )
        setMlData(null)
      }
    } catch (err) {
      console.error(err)

      setError(
        err?.response?.data?.detail ||
          err?.message ||
          'Unable to load your personalized roadmap.'
      )
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    loadRoadmap()
  }, [])

  const summary = roadmapData?.summary || {}
  const nextActions = Array.isArray(roadmapData?.next_actions)
    ? roadmapData.next_actions
    : []
  const rawPhases = Array.isArray(roadmapData?.roadmap)
    ? roadmapData.roadmap
    : []

  const mlRecommendations = useMemo(() => {
    if (Array.isArray(mlData)) return mlData
    if (Array.isArray(mlData?.recommendations)) {
      return mlData.recommendations
    }
    if (Array.isArray(mlData?.items)) return mlData.items
    return []
  }, [mlData])

  // The backend roadmap remains the source of truth for learning content.
  // This layer only recalculates ordering from evidence already returned by
  // SkillBridge: concept priority + opportunity gaps + assessment weakness.
  // No synthetic ML score is invented here.
  const phases = useMemo(() => {
    const mlGapCountBySkill = new Map()
    const weakAssessmentBySkill = new Map()

    mlRecommendations.forEach((item) => {
      const gaps = item?.skill_analysis?.missing_skills || []

      gaps.forEach((gap) => {
        const name =
          typeof gap === 'string'
            ? gap
            : gap?.skill || gap?.name

        if (!name) return
        const key = String(name).trim().toLowerCase()
        mlGapCountBySkill.set(
          key,
          (mlGapCountBySkill.get(key) || 0) + 1
        )
      })

      const assessment = item?.assessment_analysis || {}
      ;(assessment.weak_required_skills || []).forEach((entry) => {
        const name = entry?.skill
        if (!name) return

        const key = String(name).trim().toLowerCase()
        const score = Number(entry?.assessment_score)
        if (!Number.isFinite(score)) return

        const previous = weakAssessmentBySkill.get(key)
        if (previous === undefined || score < previous) {
          weakAssessmentBySkill.set(key, score)
        }
      })
    })

    return rawPhases
      .map((phase) => {
        const skill = phase?.skill || {}
        const skillName = String(skill?.skill || '').trim()
        const key = skillName.toLowerCase()

        const baseScore = Number(skill?.priority?.score || 0)
        const conceptScores = (skill?.concept_actions || [])
          .map((concept) => Number(concept?.priority_score || 0))
          .filter((score) => Number.isFinite(score))

        const strongestConceptScore = conceptScores.length
          ? Math.max(...conceptScores)
          : 0

        const mlGapCount = mlGapCountBySkill.get(key) || 0
        const weakAssessmentScore = weakAssessmentBySkill.get(key)

        // Evidence adjustments are deliberately capped so ML/assessment
        // evidence can influence ordering without overwhelming the roadmap
        // engine's existing priority calculation.
        const mlDemandBoost = Math.min(12, mlGapCount * 2)
        const assessmentWeaknessBoost =
          weakAssessmentScore !== undefined
            ? Math.min(15, Math.max(0, (70 - weakAssessmentScore) * 0.35))
            : 0

        const adaptivePriorityScore = Math.min(100, Math.max(
          baseScore,
          strongestConceptScore,
          baseScore + mlDemandBoost + assessmentWeaknessBoost
        ))

        const adaptivePriorityLevel =
          adaptivePriorityScore >= 70
            ? 'high'
            : adaptivePriorityScore >= 50
              ? 'medium'
              : 'low'

        return {
          ...phase,
          adaptive_priority_score: Number(adaptivePriorityScore.toFixed(2)),
          adaptive_priority_level: adaptivePriorityLevel,
          adaptive_priority_reasons: {
            base_score: Number(baseScore.toFixed(2)),
            strongest_concept_score: Number(strongestConceptScore.toFixed(2)),
            ml_gap_count: mlGapCount,
            assessment_score: weakAssessmentScore ?? null,
          },
        }
      })
      .sort((a, b) => {
        const aHasSkill = Boolean(a?.skill?.skill)
        const bHasSkill = Boolean(b?.skill?.skill)

        if (aHasSkill !== bHasSkill) {
          return aHasSkill ? -1 : 1
        }

        return (b.adaptive_priority_score || 0) -
          (a.adaptive_priority_score || 0)
      })
      .map((phase, index) => ({
        ...phase,
        phase: index + 1,
        status: index === 0 && phase?.skill?.skill
          ? 'active'
          : phase.status === 'active'
            ? 'next'
            : phase.status,
      }))
  }, [rawPhases, mlRecommendations])

  const activePhase = useMemo(
    () =>
      phases.find(
        (phase) => phase.status === 'active'
      ) || phases[0],
    [phases]
  )

  const mlGapSkills = useMemo(() => {
    const skills = new Map()

    mlRecommendations.forEach((item) => {
      const gaps = item?.skill_analysis?.missing_skills || []

      gaps.forEach((gap) => {
        const name =
          typeof gap === 'string'
            ? gap
            : gap?.skill || gap?.name

        if (!name) return

        const key = String(name).trim().toLowerCase()
        const current = skills.get(key) || {
          skill: name,
          count: 0,
          opportunities: 0,
        }

        current.count += 1
        current.opportunities += 1
        skills.set(key, current)
      })
    })

    return Array.from(skills.values())
      .sort((a, b) => b.count - a.count)
      .slice(0, 5)
  }, [mlRecommendations])

  const assessmentEvidence = useMemo(() => {
    const map = new Map()

    mlRecommendations.forEach((item) => {
      const analysis = item?.assessment_analysis || {}

      ;(analysis.weak_required_skills || []).forEach((entry) => {
        const name = entry?.skill
        if (!name) return

        const key = String(name).trim().toLowerCase()
        map.set(key, {
          skill: name,
          score: Number(entry?.assessment_score || 0),
          source: 'assessment',
        })
      })
    })

    return Array.from(map.values()).slice(0, 5)
  }, [mlRecommendations])

  const averageMlMatch = useMemo(() => {
    if (!mlRecommendations.length) return null

    const values = mlRecommendations
      .map((item) =>
        Number(
          item?.match_score?.score ??
            item?.match_score ??
            item?.explanation?.estimated_match_score ??
            0
        )
      )
      .filter((value) => Number.isFinite(value))

    if (!values.length) return null
    return values.reduce((sum, value) => sum + value, 0) / values.length
  }, [mlRecommendations])

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl p-6">
        <div className="animate-pulse space-y-5">
          <div className="h-36 rounded-3xl bg-slate-100" />
          <div className="grid gap-4 md:grid-cols-4">
            <div className="h-24 rounded-2xl bg-slate-100" />
            <div className="h-24 rounded-2xl bg-slate-100" />
            <div className="h-24 rounded-2xl bg-slate-100" />
            <div className="h-24 rounded-2xl bg-slate-100" />
          </div>

          <div className="h-40 rounded-3xl bg-slate-100" />
          <div className="h-40 rounded-3xl bg-slate-100" />
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="mx-auto max-w-3xl p-6">
        <div className="rounded-3xl border border-red-200 bg-red-50 p-6">
          <h1 className="text-xl font-bold text-red-900">
            Personalized Roadmap unavailable
          </h1>

          <p className="mt-2 text-sm text-red-800">
            {error}
          </p>

          <button
            type="button"
            onClick={() => loadRoadmap()}
            className="mt-5 inline-flex items-center gap-2 rounded-xl bg-red-900 px-4 py-2.5 text-sm font-semibold text-white"
          >
            Try again
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-full bg-slate-50">
      <div className="mx-auto max-w-7xl p-4 md:p-6 lg:p-8">

        {/* HERO */}
        <section className="overflow-hidden rounded-3xl bg-slate-900 p-6 text-white shadow-sm md:p-8">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div className="max-w-3xl">
              <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1.5 text-xs font-semibold text-teal-200">
                <Brain className="h-4 w-4" />
                AI Personalized Career Roadmap
              </div>

              <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
                Your next steps are personalized.
              </h1>

              <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300 md:text-base">
                SkillBridge continuously analyzes your skills,
                opportunity requirements, assessments and concept
                mastery to determine what you should work on next.
              </p>

              <div className="mt-5 flex flex-wrap gap-3">
                <span className="rounded-xl bg-white/10 px-3 py-2 text-xs text-slate-200">
                  Roadmap version:{' '}
                  {roadmapData?.roadmap_version ||
                    '8D'}
                </span>

                {roadmapData?.personalization
                  ?.adaptive && (
                  <span className="rounded-xl bg-teal-500/20 px-3 py-2 text-xs font-semibold text-teal-200">
                    Adaptive roadmap enabled
                  </span>
                )}
              </div>
            </div>

            <button
              type="button"
              onClick={() =>
                loadRoadmap(true)
              }
              disabled={refreshing}
              className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-slate-900 disabled:opacity-60"
            >
              <RefreshCw
                className={`h-4 w-4 ${
                  refreshing
                    ? 'animate-spin'
                    : ''
                }`}
              />
              Recalculate roadmap
            </button>
          </div>
        </section>

        {/* SUMMARY */}
        <section className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">
              Skills analyzed
            </p>

            <p className="mt-1 text-3xl font-bold text-slate-900">
              {summary.total_skills_analyzed ||
                0}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">
              Concept gaps
            </p>

            <p className="mt-1 text-3xl font-bold text-slate-900">
              {summary.concept_gap_count ||
                0}
            </p>

            <p className="mt-1 text-xs text-red-600">
              {summary.critical_concept_count ||
                0}{' '}
              critical
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">
              Skills needing assessment
            </p>

            <p className="mt-1 text-3xl font-bold text-slate-900">
              {summary.skills_without_assessment_data ||
                0}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">
              Roadmap phases
            </p>

            <p className="mt-1 text-3xl font-bold text-slate-900">
              {phases.length}
            </p>
          </div>
        </section>

        {/* ML + ASSESSMENT PRIORITY */}
        {mlRecommendations.length > 0 && (
          <section className="mt-5 rounded-3xl border border-indigo-200 bg-indigo-50/60 p-5 md:p-6">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <Brain className="h-5 w-5 text-indigo-700" />
                  <p className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                    ML + Assessment Priority
                  </p>
                </div>

                <h2 className="mt-2 text-xl font-bold text-slate-900">
                  Your roadmap is being guided by evidence
                </h2>

                <p className="mt-1 max-w-3xl text-sm leading-6 text-slate-600">
                  Skill gaps, assessment evidence and opportunity fit are now shown together so the highest-impact learning areas can be tackled first.
                </p>
              </div>

              {averageMlMatch !== null && (
                <div className="shrink-0 rounded-2xl bg-white px-4 py-3 shadow-sm">
                  <p className="text-xs text-slate-500">Average ML opportunity fit</p>
                  <p className="text-2xl font-black text-indigo-700">
                    {formatNumber(averageMlMatch, 1)}%
                  </p>
                </div>
              )}
            </div>

            <div className="mt-4 grid gap-3 md:grid-cols-2">
              <div className="rounded-2xl border border-indigo-100 bg-white p-4">
                <p className="text-xs font-bold uppercase tracking-wide text-slate-500">
                  ML opportunity gaps
                </p>

                {mlGapSkills.length > 0 ? (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {mlGapSkills.map((item) => (
                      <span
                        key={getDisplayText(item.skill, 'Skill')}
                        className="rounded-full bg-red-50 px-3 py-1.5 text-xs font-semibold text-red-700"
                      >
                        {getDisplayText(item.skill, 'Skill')}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="mt-2 text-sm text-slate-500">
                    No repeated ML skill gaps detected yet.
                  </p>
                )}
              </div>

              <div className="rounded-2xl border border-indigo-100 bg-white p-4">
                <p className="text-xs font-bold uppercase tracking-wide text-slate-500">
                  Assessment evidence
                </p>

                {assessmentEvidence.length > 0 ? (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {assessmentEvidence.map((item) => (
                      <span
                        key={getDisplayText(item.skill, 'Skill')}
                        className="rounded-full bg-orange-50 px-3 py-1.5 text-xs font-semibold text-orange-700"
                      >
                        {getDisplayText(item.skill, 'Skill')}: {formatNumber(item.score, 0)}%
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="mt-2 text-sm text-slate-500">
                    Complete more assessments to make this priority signal stronger.
                  </p>
                )}
              </div>
            </div>
          </section>
        )}

        {/* CURRENT NEXT ACTION */}
        {activePhase && (
          <section className="mt-5 rounded-3xl border border-teal-200 bg-teal-50 p-5 md:p-6">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <Trophy className="h-5 w-5 text-teal-700" />

                  <p className="text-xs font-bold uppercase tracking-wider text-teal-700">
                    Current focus
                  </p>
                </div>

                <h2 className="mt-2 text-xl font-bold text-slate-900">
                  {getDisplayText(activePhase.title, 'Roadmap phase')}
                </h2>

                <p className="mt-1 text-sm text-slate-600">
                  {getDisplayText(activePhase.goal)}
                </p>
              </div>

              {activePhase.skill?.skill && (
                <div className="rounded-2xl bg-white px-4 py-3 shadow-sm">
                  <p className="text-xs text-slate-500">
                    Priority
                  </p>

                  <p className="text-lg font-bold text-slate-900">
                    {formatNumber(
                      activePhase.skill
                        ?.priority?.score,
                      2
                    )}
                  </p>
                </div>
              )}
            </div>
          </section>
        )}

        {/* NEXT ACTIONS */}
        {nextActions.length > 0 && (
          <section className="mt-5 rounded-3xl border border-slate-200 bg-white p-5 md:p-6">
            <SectionTitle
              icon={Target}
              title="What should you do next?"
              subtitle="These actions are generated from the current evidence available for your profile."
            />

            <div className="grid gap-3 lg:grid-cols-2">
              {nextActions.map(
                (action, index) => (
                  <div
                    key={index}
                    className="rounded-2xl border border-slate-200 bg-slate-50 p-4"
                  >
                    <div className="flex items-start gap-3">
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-white font-bold text-slate-700 shadow-sm">
                        {index + 1}
                      </div>

                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <h3 className="font-semibold text-slate-900">
                            {getConceptLabel(action.skill)}
                          </h3>

                          {action.concept && (
                            <span className="rounded-lg bg-white px-2 py-1 text-xs text-slate-600">
                              {getConceptLabel(action.concept)}
                            </span>
                          )}

                          <span
                            className={`rounded-full border px-2 py-1 text-[11px] font-semibold ${getPriorityClasses(
                              action.priority
                            )}`}
                          >
                            {action.priority}
                          </span>
                        </div>

                        <p className="mt-2 text-sm text-slate-600">
                          {getDisplayText(action.action, 'Action')}
                        </p>
                      </div>

                      <ArrowRight className="mt-1 h-4 w-4 shrink-0 text-slate-400" />
                    </div>
                  </div>
                )
              )}
            </div>
          </section>
        )}

        {/* ROADMAP */}
        <section className="mt-5">
          <div className="mb-5">
            <h2 className="text-2xl font-bold text-slate-900">
              Your adaptive roadmap
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Each phase contains learning, practice,
              projects and assessment actions.
            </p>
          </div>

          <div className="space-y-4">
            {phases.map((phase, index) => (
              <SkillPhase
                key={`${phase.phase}-${index}`}
                phase={phase}
                index={index}
              />
            ))}
          </div>

          {phases.length === 0 && (
            <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-8 text-center">
              <Target className="mx-auto h-8 w-8 text-slate-400" />

              <h3 className="mt-3 font-semibold text-slate-900">
                No roadmap phases yet
              </h3>

              <p className="mt-1 text-sm text-slate-500">
                Complete your profile and assessments so
                SkillBridge can build your personalized path.
              </p>
            </div>
          )}
        </section>

        {/* CONTINUOUS LOOP */}
        <section className="mt-5 rounded-3xl border border-slate-200 bg-white p-5 md:p-6">
          <SectionTitle
            icon={RefreshCw}
            title="The roadmap is not static"
            subtitle="New evidence changes the next recommendation."
          />

          <div className="grid gap-3 md:grid-cols-6">
            {[
              'Learn',
              'Practice',
              'Build',
              'Assess',
              'Reassess',
              'Recalculate',
            ].map((item, index) => (
              <div
                key={item}
                className="relative rounded-2xl border border-slate-200 bg-slate-50 p-4 text-center"
              >
                <div className="mx-auto flex h-9 w-9 items-center justify-center rounded-full bg-slate-900 text-xs font-bold text-white">
                  {index + 1}
                </div>

                <p className="mt-2 text-sm font-semibold text-slate-800">
                  {item}
                </p>
              </div>
            ))}
          </div>
        </section>

        <div className="mt-6 flex flex-wrap items-center gap-3">
          <Link
            to="/student/skill-gap"
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            View Skill Gap
            <ArrowRight className="h-4 w-4" />
          </Link>

          <Link
            to="/student/assessments"
            className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-800"
          >
            Take Assessments
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

      </div>
    </div>
  )
}

class PersonalizedRoadmapErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, info) {
    console.error('PersonalizedRoadmapPage render error:', error, info)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-full bg-slate-50 p-6">
          <div className="mx-auto max-w-3xl rounded-3xl border border-red-200 bg-white p-6 shadow-sm">
            <h1 className="text-xl font-bold text-red-900">
              Personalized Roadmap could not render
            </h1>
            <p className="mt-2 text-sm text-slate-600">
              The page received an unexpected data shape. Refresh once; if it persists, the exact error below identifies the failing field.
            </p>
            <pre className="mt-4 max-h-48 overflow-auto rounded-xl bg-slate-900 p-4 text-xs text-white">
              {String(this.state.error?.message || this.state.error)}
            </pre>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="mt-4 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white"
            >
              Reload roadmap
            </button>
          </div>
        </div>
      )
    }

    return this.props.children
  }
}

export default function PersonalizedRoadmapPage() {
  return (
    <PersonalizedRoadmapErrorBoundary>
      <PersonalizedRoadmapPageContent />
    </PersonalizedRoadmapErrorBoundary>
  )
}
