import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import StatusBadge from '../../components/StatusBadge'

const STATUS_OPTIONS = [
  'applied',
  'shortlisted',
  'assessment',
  'interview',
  'selected',
  'rejected',
  'internship_completed',
]

function safeNumber(value, fallback = 0) {
  const number = Number(value)

  return Number.isFinite(number)
    ? number
    : fallback
}

function formatScore(value) {
  return Math.round(
    safeNumber(value)
  )
}

function getFitClasses(status) {
  const normalized = String(
    status || ''
  ).toLowerCase()

  if (normalized === 'strong fit') {
    return {
      badge:
        'bg-green-100 text-green-700 border-green-200',
      card:
        'border-green-200 bg-green-50/40',
    }
  }

  if (normalized === 'trainable') {
    return {
      badge:
        'bg-amber-100 text-amber-700 border-amber-200',
      card:
        'border-amber-200 bg-amber-50/40',
    }
  }

  return {
    badge:
      'bg-red-100 text-red-700 border-red-200',
    card:
      'border-red-200 bg-red-50/40',
  }
}

function getScoreClasses(score) {
  const value = safeNumber(score)

  if (value >= 80) {
    return 'text-green-600'
  }

  if (value >= 60) {
    return 'text-amber-600'
  }

  return 'text-red-600'
}

function formatModelName(name) {
  const names = {
    linear_regression:
      'Linear Regression',

    logistic_regression:
      'Logistic Regression',

    knn:
      'KNN',

    decision_tree:
      'Decision Tree',

    random_forest:
      'Random Forest',

    kmeans:
      'K-Means',
  }

  return (
    names[name]
    || String(name || '')
      .replaceAll('_', ' ')
      .replace(/\b\w/g, char =>
        char.toUpperCase()
      )
  )
}

export default function ApplicantsPage() {
  const { opportunityId } = useParams()

  const [applicants, setApplicants] =
    useState(null)

  const [candidate, setCandidate] =
    useState(null)

  const [feedbackTarget, setFeedbackTarget] =
    useState(null)

  const [
    aiCandidates,
    setAiCandidates,
  ] = useState(null)

  const [
    aiLoading,
    setAiLoading,
  ] = useState(false)

  const [
    aiError,
    setAiError,
  ] = useState('')

  const [
    selectedAiCandidate,
    setSelectedAiCandidate,
  ] = useState(null)

  const load = () => {
    const url = opportunityId
      ? `/company/opportunities/${opportunityId}/applicants`
      : '/company/applications'

    api
      .get(url)
      .then(res => {
        setApplicants(
          Array.isArray(res.data)
            ? res.data
            : []
        )
      })
      .catch(err => {
        toast.error(
          err.response?.data?.detail
          || 'Could not load applicants.'
        )

        setApplicants([])
      })
  }

  useEffect(() => {
    load()
  }, [opportunityId])

  const updateStatus = async (
    id,
    status
  ) => {
    try {
      await api.put(
        `/company/applications/${id}/status`,
        { status }
      )

      toast.success(
        'Status updated.'
      )

      load()
    } catch (err) {
      toast.error(
        err.response?.data?.detail
        || 'Could not update status.'
      )
    }
  }

  const completeInternship = async (
    id
  ) => {
    try {
      await api.put(
        `/company/applications/${id}/complete-internship`
      )

      toast.success(
        'Marked as internship completed.'
      )

      load()
    } catch (err) {
      toast.error(
        err.response?.data?.detail
        || 'Could not complete internship.'
      )
    }
  }

  const viewCandidate = async (
    id
  ) => {
    try {
      const res = await api.get(
        `/company/applications/${id}/candidate`
      )

      setCandidate(res.data)
    } catch (err) {
      toast.error(
        err.response?.data?.detail
        || 'Could not load candidate.'
      )
    }
  }

  const loadAiCandidates = async () => {
    if (!opportunityId) {
      toast.error(
        'AI Candidate Intelligence is available after selecting an opportunity.'
      )

      return
    }

    setAiLoading(true)
    setAiError('')

    try {
      const res = await api.get(
        `/company/opportunities/${opportunityId}/ai-candidates`,
        {
          params: {
            mode: 'auto',
          },
        }
      )

      setAiCandidates(
        res.data
      )
    } catch (err) {
      const detail =
        err.response?.data?.detail
        || 'Could not load AI candidate intelligence.'

      setAiError(detail)
      setAiCandidates(null)

      toast.error(detail)
    } finally {
      setAiLoading(false)
    }
  }

  if (!applicants) {
    return <LoadingSpinner />
  }

  const aiCandidateList =
    Array.isArray(
      aiCandidates?.candidates
    )
      ? aiCandidates.candidates
      : []

  return (
    <div className="space-y-6">

      {/* ==================================================
          PAGE HEADER
      ================================================== */}

      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">

        <div>
          <h1 className="page-title">
            Applicants
          </h1>

          <p className="page-sub mt-1">
            Review applicants, manage recruitment
            status and use AI-powered candidate
            intelligence.
          </p>
        </div>

        {opportunityId && (
          <button
            className="btn-primary"
            onClick={loadAiCandidates}
            disabled={aiLoading}
          >
            {aiLoading
              ? 'Analysing candidates…'
              : '🤖 AI Candidate Intelligence'}
          </button>
        )}

      </div>


      {/* ==================================================
          AI CANDIDATE INTELLIGENCE
      ================================================== */}

      {opportunityId && aiCandidates && (
        <section className="space-y-5">

          {/* AI HEADER CARD */}

          <div className="rounded-2xl border border-indigo-200 bg-gradient-to-r from-indigo-50 via-white to-teal-50 p-6">

            <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">

              <div>
                <div className="flex items-center gap-2">

                  <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-lg text-white">
                    🤖
                  </span>

                  <div>
                    <h2 className="text-xl font-bold text-gray-900">
                      AI Candidate Intelligence
                    </h2>

                    <p className="text-sm text-gray-600">
                      {aiCandidates.opportunity?.title
                        || 'Opportunity'}
                    </p>
                  </div>

                </div>

                <p className="mt-3 max-w-3xl text-sm text-gray-600">
                  Candidates are analysed using six ML
                  models to estimate fit, identify
                  strengths and highlight skill gaps.
                </p>
              </div>

              <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-800">
                {aiCandidates.methodology?.warning
                  || 'AI output is an assistive signal and should not be the sole basis for hiring decisions.'}
              </div>

            </div>


            {/* SUMMARY */}

            <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">

              <SummaryCard
                label="Applicants"
                value={
                  aiCandidates.total_applicants
                  ?? 0
                }
              />

              <SummaryCard
                label="Strong Fit"
                value={
                  aiCandidates.summary?.strong_fit
                  ?? 0
                }
                valueClass="text-green-600"
              />

              <SummaryCard
                label="Trainable"
                value={
                  aiCandidates.summary?.trainable
                  ?? 0
                }
                valueClass="text-amber-600"
              />

              <SummaryCard
                label="Weak Fit"
                value={
                  aiCandidates.summary?.weak_fit
                  ?? 0
                }
                valueClass="text-red-600"
              />

            </div>

          </div>


          {/* AI ERROR */}

          {aiError && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {aiError}
            </div>
          )}


          {/* AI EMPTY STATE */}

          {!aiLoading &&
            aiCandidateList.length === 0 && (
              <div className="card p-8 text-center">

                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-indigo-50 text-2xl">
                  🤖
                </div>

                <h3 className="mt-4 text-lg font-semibold text-gray-900">
                  No applicants to analyse yet
                </h3>

                <p className="mx-auto mt-2 max-w-lg text-sm text-gray-500">
                  Once students apply to this opportunity,
                  AI Candidate Intelligence will analyse
                  their fit, skill coverage, missing skills
                  and trainability.
                </p>

              </div>
            )}


          {/* AI CANDIDATE LIST */}

          {aiCandidateList.length > 0 && (
            <div className="space-y-4">

              {aiCandidateList.map(
                candidateItem => (
                  <AiCandidateCard
                    key={
                      candidateItem.application_id
                    }
                    candidate={
                      candidateItem
                    }
                    onView={() =>
                      setSelectedAiCandidate(
                        candidateItem
                      )
                    }
                  />
                )
              )}

            </div>
          )}

        </section>
      )}


      {/* ==================================================
          NORMAL APPLICANTS
      ================================================== */}

      <div>

        <div className="mb-4 flex items-center justify-between">

          <div>
            <h2 className="text-lg font-semibold text-gray-900">
              Applicant List
            </h2>

            <p className="text-sm text-gray-500">
              Existing recruitment workflow
            </p>
          </div>

          <span className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-600">
            {applicants.length} applicant
            {applicants.length !== 1
              ? 's'
              : ''}
          </span>

        </div>


        {applicants.length === 0 ? (
          <EmptyState
            title="No applicants yet"
            description="Applicants will appear here once students apply."
          />
        ) : (
          <div className="space-y-3">

            {applicants.map(a => (

              <div
                key={a.id}
                className="card flex flex-wrap items-center justify-between gap-4 p-5"
              >

                <div>
                  <p className="text-sm font-semibold text-gray-900">
                    {a.student_name
                      || 'Student'}
                  </p>

                  <p className="text-xs text-gray-500">
                    {a.opportunity_title}
                  </p>
                </div>


                <div className="flex flex-wrap items-center gap-3">

                  <span className="text-sm font-semibold text-brand-700">
                    {formatScore(
                      a.match_score
                    )}
                    % match
                  </span>

                  <StatusBadge
                    status={a.status}
                  />

                  <select
                    className="rounded-lg border border-gray-300 px-2 py-1.5 text-xs"
                    value={a.status}
                    onChange={e =>
                      updateStatus(
                        a.id,
                        e.target.value
                      )
                    }
                  >
                    {STATUS_OPTIONS.map(
                      status => (
                        <option
                          key={status}
                          value={status}
                        >
                          {status.replace(
                            '_',
                            ' '
                          )}
                        </option>
                      )
                    )}
                  </select>

                  <button
                    className="text-xs font-medium text-brand-600"
                    onClick={() =>
                      viewCandidate(
                        a.id
                      )
                    }
                  >
                    View candidate
                  </button>

                  {a.status !==
                    'internship_completed' && (
                    <button
                      className="text-xs font-medium text-teal-600"
                      onClick={() =>
                        completeInternship(
                          a.id
                        )
                      }
                    >
                      Complete internship
                    </button>
                  )}

                  {[
                    'interview',
                    'selected',
                    'internship_completed',
                  ].includes(
                    a.status
                  ) && (
                    <button
                      className="text-xs font-medium text-gray-600"
                      onClick={() =>
                        setFeedbackTarget(
                          a.id
                        )
                      }
                    >
                      Feedback
                    </button>
                  )}

                </div>

              </div>

            ))}

          </div>
        )}

      </div>


      {/* ==================================================
          NORMAL CANDIDATE MODAL
      ================================================== */}

      {candidate && (
        <CandidateModal
          candidate={candidate}
          onClose={() =>
            setCandidate(null)
          }
        />
      )}


      {/* ==================================================
          AI CANDIDATE DETAIL MODAL
      ================================================== */}

      {selectedAiCandidate && (
        <AiCandidateDetailModal
          candidate={
            selectedAiCandidate
          }
          onClose={() =>
            setSelectedAiCandidate(
              null
            )
          }
        />
      )}


      {/* ==================================================
          FEEDBACK MODAL
      ================================================== */}

      {feedbackTarget && (
        <FeedbackModal
          applicationId={
            feedbackTarget
          }
          onClose={() =>
            setFeedbackTarget(
              null
            )
          }
        />
      )}

    </div>
  )
}


/* ==========================================================
   SUMMARY CARD
========================================================== */

function SummaryCard({
  label,
  value,
  valueClass = 'text-gray-900',
}) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4">
      <p className="text-xs font-medium text-gray-500">
        {label}
      </p>

      <p
        className={`mt-1 text-2xl font-bold ${valueClass}`}
      >
        {value}
      </p>
    </div>
  )
}


/* ==========================================================
   AI CANDIDATE CARD
========================================================== */

function AiCandidateCard({
  candidate,
  onView,
}) {
  const fitClasses =
    getFitClasses(
      candidate.status
    )

  const score =
    safeNumber(
      candidate.ai_fit_score
    )

  return (
    <div
      className={`rounded-2xl border p-5 ${fitClasses.card}`}
    >

      <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">

        {/* Candidate */}

        <div className="min-w-0 flex-1">

          <div className="flex items-start gap-3">

            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-indigo-100 font-bold text-indigo-700">
              {(
                candidate.candidate?.full_name
                || 'S'
              )
                .charAt(0)
                .toUpperCase()}
            </div>

            <div className="min-w-0">

              <div className="flex flex-wrap items-center gap-2">

                <h3 className="text-base font-bold text-gray-900">
                  {candidate.candidate?.full_name
                    || 'Student'}
                </h3>

                <span
                  className={`rounded-full border px-2.5 py-1 text-xs font-semibold ${fitClasses.badge}`}
                >
                  {candidate.status
                    || 'Unknown'}
                </span>

              </div>

              <p className="mt-1 text-xs text-gray-500">
                Rank #
                {candidate.rank
                  || '-'}
                {' · '}
                Application #
                {candidate.application_id
                  || '-'}
              </p>

            </div>

          </div>


          {/* Strengths */}

          {candidate.strengths?.length >
            0 && (
            <div className="mt-4">

              <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
                Strengths
              </p>

              <div className="mt-2 flex flex-wrap gap-2">

                {candidate.strengths
                  .slice(0, 6)
                  .map(skill => (
                    <span
                      key={skill}
                      className="rounded-full bg-green-100 px-2.5 py-1 text-xs font-medium text-green-700"
                    >
                      ✓ {skill}
                    </span>
                  ))}

              </div>

            </div>
          )}


          {/* Missing skills */}

          {candidate.missing_skills?.length >
            0 && (
            <div className="mt-3">

              <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
                Missing / Improve
              </p>

              <div className="mt-2 flex flex-wrap gap-2">

                {candidate.missing_skills
                  .slice(0, 6)
                  .map(skill => (
                    <span
                      key={skill}
                      className="rounded-full bg-amber-100 px-2.5 py-1 text-xs font-medium text-amber-700"
                    >
                      ⚠ {skill}
                    </span>
                  ))}

              </div>

            </div>
          )}

        </div>


        {/* Score */}

        <div className="flex min-w-[180px] flex-col items-start gap-3 lg:items-end">

          <div className="text-left lg:text-right">

            <p className="text-xs font-medium text-gray-500">
              AI Fit Score
            </p>

            <p
              className={`text-4xl font-bold ${getScoreClasses(
                score
              )}`}
            >
              {formatScore(
                score
              )}
              %
            </p>

          </div>


          <div className="w-full lg:w-48">

            <div className="h-2 overflow-hidden rounded-full bg-gray-200">

              <div
                className={`h-full rounded-full ${
                  score >= 80
                    ? 'bg-green-500'
                    : score >= 60
                    ? 'bg-amber-500'
                    : 'bg-red-500'
                }`}
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(
                      0,
                      score
                    )
                  )}%`,
                }}
              />

            </div>

            <div className="mt-1 flex justify-between text-[10px] text-gray-400">
              <span>0</span>
              <span>50</span>
              <span>100</span>
            </div>

          </div>


          <button
            className="btn-secondary w-full lg:w-auto"
            onClick={onView}
          >
            View AI Explanation
          </button>

        </div>

      </div>


      {/* Coverage */}

      <div className="mt-5 grid grid-cols-1 gap-3 border-t border-gray-200/70 pt-4 sm:grid-cols-3">

        <Metric
          label="Mandatory Coverage"
          value={`${formatScore(
            candidate.mandatory_coverage
          )}%`}
        />

        <Metric
          label="Weighted Skill Match"
          value={`${formatScore(
            candidate.weighted_skill_match
          )}%`}
        />

        <Metric
          label="Prediction Source"
          value={
            candidate.is_synthetic_demo
              ? 'Demo Model'
              : 'Production Model'
          }
        />

      </div>

    </div>
  )
}


/* ==========================================================
   METRIC
========================================================== */

function Metric({
  label,
  value,
}) {
  return (
    <div className="rounded-xl bg-white/70 p-3">

      <p className="text-[11px] font-medium uppercase tracking-wide text-gray-400">
        {label}
      </p>

      <p className="mt-1 text-sm font-bold text-gray-800">
        {value}
      </p>

    </div>
  )
}


/* ==========================================================
   AI DETAIL MODAL
========================================================== */

function AiCandidateDetailModal({
  candidate,
  onClose,
}) {
  const fitClasses =
    getFitClasses(
      candidate.status
    )

  const models =
    candidate.models
    || {}

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 px-4"
      onClick={onClose}
    >

      <div
        className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl bg-white p-6 shadow-xl"
        onClick={e =>
          e.stopPropagation()
        }
      >

        {/* Header */}

        <div className="flex items-start justify-between gap-4">

          <div>

            <div className="flex flex-wrap items-center gap-2">

              <h2 className="text-xl font-bold text-gray-900">
                {candidate.candidate?.full_name
                  || 'Candidate'}
              </h2>

              <span
                className={`rounded-full border px-3 py-1 text-xs font-semibold ${fitClasses.badge}`}
              >
                {candidate.status}
              </span>

            </div>

            <p className="mt-1 text-sm text-gray-500">
              AI Candidate Intelligence
            </p>

          </div>

          <button
            className="text-2xl leading-none text-gray-400 hover:text-gray-700"
            onClick={onClose}
          >
            ×
          </button>

        </div>


        {/* Score */}

        <div className="mt-6 grid grid-cols-1 gap-4 md:grid-cols-3">

          <div className="rounded-xl border border-indigo-100 bg-indigo-50 p-4">

            <p className="text-xs font-medium text-indigo-600">
              AI Fit Score
            </p>

            <p
              className={`mt-1 text-3xl font-bold ${getScoreClasses(
                candidate.ai_fit_score
              )}`}
            >
              {formatScore(
                candidate.ai_fit_score
              )}
              %
            </p>

          </div>

          <div className="rounded-xl border border-gray-200 bg-gray-50 p-4">

            <p className="text-xs font-medium text-gray-500">
              Mandatory Coverage
            </p>

            <p className="mt-1 text-2xl font-bold text-gray-900">
              {formatScore(
                candidate.mandatory_coverage
              )}
              %
            </p>

          </div>

          <div className="rounded-xl border border-gray-200 bg-gray-50 p-4">

            <p className="text-xs font-medium text-gray-500">
              Weighted Skill Match
            </p>

            <p className="mt-1 text-2xl font-bold text-gray-900">
              {formatScore(
                candidate.weighted_skill_match
              )}
              %
            </p>

          </div>

        </div>


        {/* Recommendation */}

        <div className="mt-5 rounded-xl border border-indigo-100 bg-indigo-50 p-4">

          <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">
            AI Recommendation
          </p>

          <p className="mt-2 text-sm leading-6 text-gray-700">
            {candidate.recommendation
              || 'No recommendation available.'}
          </p>

        </div>


        {/* Reasons */}

        {candidate.reasons?.length >
          0 && (
          <div className="mt-5">

            <h3 className="text-sm font-semibold text-gray-900">
              Why this candidate received this score
            </h3>

            <ul className="mt-2 space-y-2">

              {candidate.reasons.map(
                (reason, index) => (
                  <li
                    key={index}
                    className="rounded-lg bg-gray-50 p-3 text-sm text-gray-600"
                  >
                    {reason}
                  </li>
                )
              )}

            </ul>

          </div>
        )}


        {/* Strengths + Missing */}

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">

          <SkillList
            title="Strengths"
            items={
              candidate.strengths
            }
            type="success"
          />

          <SkillList
            title="Missing Skills"
            items={
              candidate.missing_skills
            }
            type="warning"
          />

        </div>


        {/* Mandatory gaps */}

        {candidate.mandatory_missing_skills?.length >
          0 && (
          <div className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4">

            <h3 className="text-sm font-semibold text-red-700">
              Mandatory Skill Gaps
            </h3>

            <div className="mt-2 flex flex-wrap gap-2">

              {candidate.mandatory_missing_skills.map(
                skill => (
                  <span
                    key={skill}
                    className="rounded-full bg-red-100 px-3 py-1 text-xs font-medium text-red-700"
                  >
                    {skill}
                  </span>
                )
              )}

            </div>

          </div>
        )}


        {/* Models */}

        <div className="mt-6">

          <h3 className="text-sm font-semibold text-gray-900">
            Six-Model Intelligence
          </h3>

          <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">

            {Object.entries(
              models
            ).map(
              ([name, result]) => (
                <div
                  key={name}
                  className="rounded-xl border border-gray-200 bg-white p-3"
                >

                  <p className="text-xs font-semibold text-gray-800">
                    {formatModelName(
                      name
                    )}
                  </p>

                  <div className="mt-1 flex flex-wrap gap-2 text-xs text-gray-500">

                    {result?.status && (
                      <span>
                        Status:{' '}
                        {result.status}
                      </span>
                    )}

                    {result?.prediction !==
                      undefined && (
                      <span>
                        Prediction:{' '}
                        {String(
                          result.prediction
                        )}
                      </span>
                    )}

                    {result?.probability !==
                      null &&
                      result?.probability !==
                        undefined && (
                        <span>
                          Probability:{' '}
                          {formatScore(
                            result.probability
                          )}
                          %
                        </span>
                      )}

                  </div>

                </div>
              )
            )}

          </div>

        </div>


        {/* Warning */}

        <div className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-4">

          <p className="text-xs leading-5 text-amber-800">

            <strong>
              Important:
            </strong>{' '}

            {candidate.is_synthetic_demo
              ? 'This candidate analysis is currently based on synthetic demo ML models. It is for prototype demonstration only and must not be used as the sole basis for real hiring decisions.'
              : 'AI output is an assistive decision-support signal and must not be used as the sole basis for real hiring decisions.'}

          </p>

        </div>


        <button
          className="btn-secondary mt-6 w-full"
          onClick={onClose}
        >
          Close
        </button>

      </div>

    </div>
  )
}


/* ==========================================================
   SKILL LIST
========================================================== */

function SkillList({
  title,
  items,
  type,
}) {
  const safeItems =
    Array.isArray(items)
      ? items
      : []

  const classes =
    type === 'success'
      ? 'bg-green-100 text-green-700'
      : 'bg-amber-100 text-amber-700'

  return (
    <div className="rounded-xl border border-gray-200 p-4">

      <h3 className="text-sm font-semibold text-gray-900">
        {title}
      </h3>

      {safeItems.length === 0 ? (
        <p className="mt-2 text-xs text-gray-400">
          None identified.
        </p>
      ) : (
        <div className="mt-3 flex flex-wrap gap-2">

          {safeItems.map(
            skill => (
              <span
                key={skill}
                className={`rounded-full px-3 py-1 text-xs font-medium ${classes}`}
              >
                {skill}
              </span>
            )
          )}

        </div>
      )}

    </div>
  )
}


/* ==========================================================
   NORMAL CANDIDATE MODAL
========================================================== */

function CandidateModal({
  candidate,
  onClose,
}) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4"
      onClick={onClose}
    >

      <div
        className="max-h-[85vh] w-full max-w-md overflow-y-auto rounded-2xl bg-white p-6"
        onClick={e =>
          e.stopPropagation()
        }
      >

        {!candidate.visible ? (

          <p className="text-sm text-gray-600">
            {candidate.message}
          </p>

        ) : (

          <div className="space-y-3">

            <h3 className="text-lg font-semibold text-gray-900">
              {candidate.full_name}
            </h3>

            <p className="page-sub">
              {candidate.preferred_role}
            </p>

            <p className="text-sm text-gray-600">
              {candidate.bio}
            </p>

            {candidate.academic_details_hidden ? (

              <p className="text-xs italic text-gray-400">
                Academic details hidden by candidate.
              </p>

            ) : (

              <p className="text-sm text-gray-700">
                {candidate.college_name}
                {' · '}
                {candidate.department}
                {' · Year '}
                {candidate.year_of_study}
                {' · CGPA '}
                {candidate.cgpa}
              </p>

            )}

            {candidate.resume_hidden ? (

              <p className="text-xs italic text-gray-400">
                Resume hidden by candidate.
              </p>

            ) : (

              candidate.resume_url && (
                <a
                  href={
                    candidate.resume_url
                  }
                  target="_blank"
                  rel="noreferrer"
                  className="text-sm font-medium text-brand-600"
                >
                  View resume
                </a>
              )

            )}

            {candidate.contact_hidden ? (

              <p className="text-xs italic text-gray-400">
                Contact details hidden by candidate.
              </p>

            ) : (

              <p className="text-sm text-gray-700">
                Email:{' '}
                {candidate.contact_email}
              </p>

            )}

          </div>

        )}

        <button
          className="btn-secondary mt-5 w-full"
          onClick={onClose}
        >
          Close
        </button>

      </div>

    </div>
  )
}


/* ==========================================================
   FEEDBACK MODAL
========================================================== */

function FeedbackModal({
  applicationId,
  onClose,
}) {
  const [
    form,
    setForm,
  ] = useState({
    feedback_stage:
      'interview',

    technical_skills_rating:
      3,

    communication_rating:
      3,

    problem_solving_rating:
      3,

    teamwork_rating:
      3,

    professionalism_rating:
      3,

    strengths: '',

    improvement_areas:
      '',

    recommended_skills:
      '',

    comments: '',

    is_visible_to_student:
      true,
  })

  const [
    submitting,
    setSubmitting,
  ] = useState(false)

  const submit = async () => {

    setSubmitting(true)

    try {

      await api.post(
        `/company/applications/${applicationId}/feedback`,
        form
      )

      toast.success(
        'Feedback submitted.'
      )

      onClose()

    } catch (err) {

      toast.error(
        err.response?.data?.detail
        || 'Could not submit feedback.'
      )

    } finally {

      setSubmitting(false)

    }
  }

  const ratingFields = [
    [
      'technical_skills_rating',
      'Technical Skills',
    ],

    [
      'communication_rating',
      'Communication',
    ],

    [
      'problem_solving_rating',
      'Problem Solving',
    ],

    [
      'teamwork_rating',
      'Teamwork',
    ],

    [
      'professionalism_rating',
      'Professionalism',
    ],
  ]

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4"
      onClick={onClose}
    >

      <div
        className="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-white p-6"
        onClick={e =>
          e.stopPropagation()
        }
      >

        <h3 className="text-lg font-semibold text-gray-900">
          Submit Feedback
        </h3>

        <div className="mt-4 space-y-3">

          <div>

            <label className="label-field">
              Feedback stage
            </label>

            <select
              className="input-field"
              value={
                form.feedback_stage
              }
              onChange={e =>
                setForm({
                  ...form,
                  feedback_stage:
                    e.target.value,
                })
              }
            >

              <option value="interview">
                Interview
              </option>

              <option value="internship_completion">
                Internship completion
              </option>

              <option value="final_selection">
                Final selection
              </option>

            </select>

          </div>


          {ratingFields.map(
            ([key, label]) => (

              <div
                key={key}
                className="flex items-center justify-between"
              >

                <label className="text-sm text-gray-700">
                  {label}
                </label>

                <input
                  type="number"
                  min={1}
                  max={5}
                  className="w-16 rounded-lg border border-gray-300 px-2 py-1 text-center text-sm"
                  value={
                    form[key]
                  }
                  onChange={e =>
                    setForm({
                      ...form,
                      [key]:
                        Number(
                          e.target.value
                        ),
                    })
                  }
                />

              </div>

            )
          )}


          <textarea
            className="input-field"
            rows={2}
            placeholder="Strengths"
            value={
              form.strengths
            }
            onChange={e =>
              setForm({
                ...form,
                strengths:
                  e.target.value,
              })
            }
          />


          <textarea
            className="input-field"
            rows={2}
            placeholder="Improvement areas"
            value={
              form.improvement_areas
            }
            onChange={e =>
              setForm({
                ...form,
                improvement_areas:
                  e.target.value,
              })
            }
          />


          <input
            className="input-field"
            placeholder="Recommended skills (comma-separated)"
            value={
              form.recommended_skills
            }
            onChange={e =>
              setForm({
                ...form,
                recommended_skills:
                  e.target.value,
              })
            }
          />


          <textarea
            className="input-field"
            rows={2}
            placeholder="Comments"
            value={
              form.comments
            }
            onChange={e =>
              setForm({
                ...form,
                comments:
                  e.target.value,
              })
            }
          />


          <label className="flex items-center gap-2 text-sm text-gray-700">

            <input
              type="checkbox"
              checked={
                form.is_visible_to_student
              }
              onChange={e =>
                setForm({
                  ...form,
                  is_visible_to_student:
                    e.target.checked,
                })
              }
            />

            Visible to student

          </label>

        </div>


        <div className="mt-5 flex justify-end gap-3">

          <button
            className="btn-secondary"
            onClick={onClose}
          >
            Cancel
          </button>

          <button
            className="btn-primary"
            disabled={
              submitting
            }
            onClick={
              submit
            }
          >
            {submitting
              ? 'Submitting…'
              : 'Submit feedback'}
          </button>

        </div>

      </div>

    </div>
  )
}