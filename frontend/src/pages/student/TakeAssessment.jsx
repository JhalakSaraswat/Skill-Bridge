
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Code, ChevronLeft, ChevronRight, Send } from 'lucide-react'

import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import AssessmentQuestion from '../../components/AssessmentQuestion'

export default function TakeAssessment() {
  const { assessmentId } = useParams()
  const navigate = useNavigate()

  const [attempt, setAttempt] = useState(null)
  const [answers, setAnswers] = useState({})
  const [index, setIndex] = useState(0)
  const [result, setResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [loadingError, setLoadingError] = useState(false)

  useEffect(() => {
    let cancelled = false

    const startAssessment = async () => {
      try {
        setLoadingError(false)

        const res = await api.post(
          `/assessments/${assessmentId}/start`
        )

        if (!cancelled) {
          setAttempt(res.data)
        }
      } catch (err) {
        if (!cancelled) {
          setLoadingError(true)
          toast.error(
            err.response?.data?.detail ||
            'Could not start assessment.'
          )
        }
      }
    }

    startAssessment()

    return () => {
      cancelled = true
    }
  }, [assessmentId])

  const updateAnswer = (questionId, field, value) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: {
        ...prev[questionId],
        [field]: value,
      },
    }))
  }

  const isAnswered = question => {
    const answer = answers[question.id]

    if (!answer) return false

    const type = (question.question_type || 'mcq').toLowerCase()

    if (type === 'mcq') {
      return Boolean(answer.selected_option)
    }

    if (type === 'coding' || type === 'debugging') {
      return Boolean(answer.code_submission?.trim())
    }

    return false
  }

  const submit = async () => {
    if (!attempt || submitting) return

    const questions = attempt.questions || []
    const unanswered = questions.filter(q => !isAnswered(q))

    if (unanswered.length > 0) {
      toast.error(
        `Please answer all questions. ${unanswered.length} remaining.`
      )
      return
    }

    const confirmed = window.confirm(
      'Are you sure you want to submit your assessment? You cannot change your answers afterwards.'
    )

    if (!confirmed) return

    setSubmitting(true)

    try {
      const payload = {
        answers: questions.map(question => {
          const answer = answers[question.id] || {}
          const type = (question.question_type || 'mcq').toLowerCase()

          if (type === 'coding' || type === 'debugging') {
            return {
              question_id: Number(question.id),
              code_submission: answer.code_submission,
            }
          }

          return {
            question_id: Number(question.id),
            selected_option: answer.selected_option,
          }
        }),
      }

      const res = await api.post(
        `/assessments/attempts/${attempt.attempt_id}/submit`,
        payload
      )

      setResult(res.data)
      toast.success('Assessment submitted successfully!')
    } catch (err) {
      toast.error(
        err.response?.data?.detail ||
        'Could not submit assessment.',
        { duration: 6000 }
      )
    } finally {
      setSubmitting(false)
    }
  }

  // RESULT SCREEN

  if (result) {
    return (
      <div className="mx-auto max-w-lg space-y-6">
        <div className="card p-8 text-center">
          <p className="text-sm font-medium text-gray-500">
            {result.assessment_title}
          </p>

          <p className="mt-3 text-5xl font-extrabold text-brand-600">
            {result.score_percentage}%
          </p>

          <p className="mt-2 text-sm text-gray-600">
            {result.correct_answers} of {result.total_questions} correct
          </p>

          <p className="mt-4 text-sm font-medium text-gray-800">
            {result.performance_message}
          </p>

          {result.recommended_next_steps?.length > 0 && (
            <ul className="mt-4 space-y-1 text-left text-sm text-gray-600">
              {result.recommended_next_steps.map((step, i) => (
                <li key={i}>• {step}</li>
              ))}
            </ul>
          )}

          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <button
              className="btn-secondary"
              onClick={() => navigate('/student/assessments')}
            >
              Back to assessments
            </button>

            <button
              className="btn-primary"
              onClick={() => navigate('/student/recommendations')}
            >
              View recommendations
            </button>
          </div>
        </div>
      </div>
    )
  }

  if (loadingError) {
    return (
      <div className="card mx-auto max-w-lg space-y-4 p-8 text-center">
        <p className="font-semibold">
          Unable to start assessment
        </p>

        <button
          className="btn-primary"
          onClick={() => window.location.reload()}
        >
          Try again
        </button>

        <button
          className="btn-secondary"
          onClick={() => navigate('/student/assessments')}
        >
          Back to assessments
        </button>
      </div>
    )
  }

  if (!attempt) {
    return <LoadingSpinner label="Starting your assessment…" />
  }

  const questions = attempt.questions || []
  const total = questions.length

  if (total === 0) {
    return (
      <div className="card p-8 text-center">
        <p className="font-semibold">
          No questions are available in this assessment.
        </p>

        <button
          className="btn-secondary mt-4"
          onClick={() => navigate('/student/assessments')}
        >
          Back to assessments
        </button>
      </div>
    )
  }

  const question = questions[index]
  const questionType = (
    question.question_type || 'mcq'
  ).toLowerCase()

  const isMCQ = questionType === 'mcq'
  const isCoding =
    questionType === 'coding' ||
    questionType === 'debugging'

  const answeredCount = questions.filter(isAnswered).length
  const currentAnswer = answers[question.id] || {}
  const isLast = index === total - 1

  return (
    <div className="mx-auto max-w-3xl space-y-5">

      {/* PROGRESS */}

      <div className="flex items-center justify-between text-sm text-gray-500">
        <span>Question {index + 1} of {total}</span>
        <span>{answeredCount}/{total} answered</span>
      </div>

      <div className="h-2 w-full overflow-hidden rounded-full bg-gray-200">
        <div
          className="h-full bg-brand-600 transition-all"
          style={{
            width: `${((index + 1) / total) * 100}%`,
          }}
        />
      </div>

      {/* QUESTION TYPE */}

      <div className="card space-y-5 p-6">

        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
            {isMCQ
              ? 'Multiple Choice'
              : questionType === 'debugging'
                ? 'Debugging'
                : isCoding
                  ? 'Coding'
                  : questionType}
          </span>

          {question.difficulty_level && (
            <span className="text-xs text-gray-500">
              Difficulty: {question.difficulty_level}
            </span>
          )}
        </div>

        {/* MCQ QUESTION */}

        {isMCQ && (
          <AssessmentQuestion
            question={question}
            index={index}
            total={total}
            selected={currentAnswer.selected_option}
            onSelect={option =>
              updateAnswer(
                question.id,
                'selected_option',
                option
              )
            }
          />
        )}

        {/* CODING / DEBUGGING QUESTION */}

        {isCoding && (
          <div className="space-y-4">

            <div>
              <h2 className="text-lg font-semibold text-gray-900">
                {question.question_text}
              </h2>

              {question.topic && (
                <p className="mt-2 text-sm text-gray-500">
                  Topic: {question.topic}
                </p>
              )}
            </div>

            {question.programming_language && (
              <div className="flex items-center gap-2 rounded-lg bg-gray-50 p-3 text-sm">
                <Code className="h-4 w-4" />

                <span className="font-medium">
                  Language:
                </span>

                {question.programming_language}
              </div>
            )}

            {question.sample_input && (
              <div>
                <p className="mb-1 text-sm font-semibold">
                  Sample Input
                </p>

                <pre className="overflow-x-auto rounded-lg bg-gray-100 p-3 text-sm">
                  {question.sample_input}
                </pre>
              </div>
            )}

            <div>
              <label className="mb-2 block text-sm font-semibold">
                Your Code
              </label>

              <textarea
                value={
                  currentAnswer.code_submission ??
                  question.starter_code ??
                  ''
                }
                onChange={e =>
                  updateAnswer(
                    question.id,
                    'code_submission',
                    e.target.value
                  )
                }
                spellCheck={false}
                autoCapitalize="off"
                autoCorrect="off"
                className="min-h-[300px] w-full rounded-xl border border-gray-300 bg-gray-950 p-4 font-mono text-sm text-green-300 outline-none focus:border-brand-500"
                placeholder="Write your solution here..."
              />

              <p className="mt-2 text-xs text-gray-500">
                Write your complete solution and submit it for evaluation.
                Hidden test cases will be used to evaluate your code.
              </p>
            </div>

          </div>
        )}

        {!isMCQ && !isCoding && (
          <div className="rounded-lg bg-yellow-50 p-4 text-sm text-yellow-800">
            This question type is not supported by the current student interface.
          </div>
        )}

      </div>

      {/* QUESTION NAVIGATION */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <button
          className="btn-secondary"
          disabled={index === 0 || submitting}
          onClick={() => setIndex(i => i - 1)}
        >
          <ChevronLeft className="mr-1 inline h-4 w-4" />
          Previous
        </button>

        {isLast ? (
          <button
            className="btn-primary"
            disabled={
              submitting ||
              answeredCount !== total ||
              total === 0
            }
            onClick={submit}
          >
            <Send className="mr-2 inline h-4 w-4" />

            {submitting
              ? 'Evaluating and submitting...'
              : `Submit (${answeredCount}/${total} answered)`}
          </button>
        ) : (
          <button
            className="btn-primary"
            disabled={submitting}
            onClick={() => setIndex(i => i + 1)}
          >
            Next
            <ChevronRight className="ml-1 inline h-4 w-4" />
          </button>
        )}

      </div>

      {/* QUESTION NAVIGATOR */}

      <div className="card p-4">
        <p className="mb-3 text-sm font-semibold">
          Question Navigator
        </p>

        <div className="flex flex-wrap gap-2">
          {questions.map((q, i) => (
            <button
              key={q.id}
              type="button"
              onClick={() => setIndex(i)}
              className={`h-9 w-9 rounded-lg border text-sm font-semibold ${
                i === index
                  ? 'border-brand-600 bg-brand-600 text-white'
                  : isAnswered(q)
                    ? 'border-green-300 bg-green-50 text-green-700'
                    : 'border-gray-300 bg-white text-gray-600'
              }`}
            >
              {i + 1}
            </button>
          ))}
        </div>

        <p className="mt-3 text-xs text-gray-500">
          Green: Answered · Blue: Current question · White: Not answered
        </p>
      </div>

    </div>
  )
}
