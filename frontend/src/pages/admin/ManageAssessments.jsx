import { useEffect, useState, useCallback } from 'react'
import toast from 'react-hot-toast'
import {
  Plus,
  Trash2,
  Sparkles,
  RefreshCw,
  BookOpen,
  Loader2,
  Code2,
  Bug,
  Database,
  ChevronDown,
} from 'lucide-react'
import api from '../../api/axios'


// ============================================================
// MANUAL QUESTION
// ============================================================

const emptyQuestion = () => ({
  question_text: '',
  option_a: '',
  option_b: '',
  option_c: '',
  option_d: '',
  correct_option: 'A',
  explanation: '',
})


// ============================================================
// CREATE ASSESSMENT FORM
// ============================================================

const emptyForm = () => ({
  title: '',
  skill_id: '',
  description: '',
  difficulty: 'beginner',
  duration_minutes: 15,
  questions: [emptyQuestion()],
})


// ============================================================
// SUPPORTED LANGUAGES
// ============================================================

const PROGRAMMING_LANGUAGES = [
  {
    value: 'Python',
    label: 'Python',
  },
  {
    value: 'C++',
    label: 'C++',
  },
  {
    value: 'Java',
    label: 'Java',
  },
  {
    value: 'JavaScript',
    label: 'JavaScript',
  },
  {
    value: 'SQL',
    label: 'SQL',
  },
]


// ============================================================
// QUESTION TYPES
// ============================================================

const QUESTION_TYPES = [
  {
    value: 'coding',
    label: 'Coding',
    description: 'Write code to solve a problem.',
    icon: Code2,
  },
  {
    value: 'debugging',
    label: 'Debugging',
    description: 'Find and fix an incorrect program/query.',
    icon: Bug,
  },
]


// ============================================================
// DIFFICULTIES
// ============================================================

const DIFFICULTIES = [
  {
    value: 'basic',
    label: 'Basic',
  },
  {
    value: 'intermediate',
    label: 'Intermediate',
  },
  {
    value: 'advanced',
    label: 'Advanced',
  },
]


// ============================================================
// COMPONENT
// ============================================================

export default function ManageAssessments() {

  // ----------------------------------------------------------
  // EXISTING STATE
  // ----------------------------------------------------------

  const [skills, setSkills] = useState([])
  const [assessments, setAssessments] = useState([])

  const [showForm, setShowForm] = useState(false)

  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)

  // ----------------------------------------------------------
  // AI GENERATOR STATE
  // ----------------------------------------------------------

  const [generatorAssessmentId, setGeneratorAssessmentId] =
    useState('')

  const [generatorLanguage, setGeneratorLanguage] =
    useState('Python')

  const [generatorQuestionType, setGeneratorQuestionType] =
    useState('coding')

  const [generatorDifficulty, setGeneratorDifficulty] =
    useState('basic')

  const [generatorCount, setGeneratorCount] =
    useState(2)

  const [generating, setGenerating] =
    useState(false)

  // ----------------------------------------------------------
  // FORM STATE
  // ----------------------------------------------------------

  const [form, setForm] =
    useState(emptyForm)


  // ==========================================================
  // LOAD DATA
  // ==========================================================

  const load = useCallback(async () => {

    setLoading(true)

    try {

      const [
        skillsResponse,
        assessmentsResponse,
      ] = await Promise.all([

        api.get('/skills'),

        api.get('/admin/assessments'),

      ])

      setSkills(
        skillsResponse.data || []
      )

      setAssessments(
        assessmentsResponse.data || []
      )

    } catch (err) {

      toast.error(
        err.response?.data?.detail ||
        'Could not load assessments.'
      )

    } finally {

      setLoading(false)

    }

  }, [])


  // ==========================================================
  // INITIAL LOAD
  // ==========================================================

  useEffect(() => {

    load()

  }, [load])


  // ==========================================================
  // ADD MANUAL QUESTION
  // ==========================================================

  const addQuestion = () => {

    setForm(prev => ({

      ...prev,

      questions: [
        ...prev.questions,
        emptyQuestion(),
      ],

    }))

  }


  // ==========================================================
  // UPDATE MANUAL QUESTION
  // ==========================================================

  const updateQuestion = (
    idx,
    field,
    value
  ) => {

    setForm(prev => {

      const questions = [
        ...prev.questions,
      ]

      questions[idx] = {

        ...questions[idx],

        [field]: value,

      }

      return {

        ...prev,

        questions,

      }

    })

  }


  // ==========================================================
  // REMOVE MANUAL QUESTION
  // ==========================================================

  const removeQuestion = idx => {

    setForm(prev => ({

      ...prev,

      questions:
        prev.questions.filter(
          (_, index) =>
            index !== idx
        ),

    }))

  }


  // ==========================================================
  // CREATE ASSESSMENT
  // ==========================================================

  const submit = async e => {

    e.preventDefault()

    if (creating) {
      return
    }

    setCreating(true)

    try {

      await api.post(
        '/admin/assessments',
        {

          ...form,

          skill_id:
            Number(form.skill_id),

          duration_minutes:
            Number(
              form.duration_minutes
            ),

        }
      )

      toast.success(
        'Assessment created successfully.'
      )

      setShowForm(false)

      setForm(
        emptyForm()
      )

      await load()

    } catch (err) {

      toast.error(
        err.response?.data?.detail ||
        'Could not create assessment.'
      )

    } finally {

      setCreating(false)

    }

  }


  // ==========================================================
  // SELECTED ASSESSMENT
  // ==========================================================

  const selectedAssessment =
    assessments.find(
      assessment =>
        String(assessment.id) ===
        String(
          generatorAssessmentId
        )
    )


  // ==========================================================
  // GENERATE AI QUESTIONS
  // ==========================================================

  const generateAIQuestions = async () => {

    if (generating) {
      return
    }

    if (!generatorAssessmentId) {

      toast.error(
        'Please select an assessment first.'
      )

      return

    }

    if (!generatorLanguage) {

      toast.error(
        'Please select a programming language.'
      )

      return

    }

    if (!generatorQuestionType) {

      toast.error(
        'Please select a question type.'
      )

      return

    }

    if (
      !generatorCount ||
      Number(generatorCount) < 1
    ) {

      toast.error(
        'Question count must be at least 1.'
      )

      return

    }

    setGenerating(true)

    try {

      /*
       * IMPORTANT:
       *
       * The assessment ID is part of the URL.
       * Therefore generated questions are attached
       * to THIS selected assessment.
       */

      const response = await api.post(

        `/admin/ai-assessments/${generatorAssessmentId}/generate`,

        {
          programming_language:
            generatorLanguage,

          question_type:
            generatorQuestionType,

          difficulty_level:
            generatorDifficulty,

          count:
            Number(generatorCount),

        }

      )

      const result =
        response.data || {}

      toast.success(

        result.message ||

        `Generated ${
          result.questions_added ??
          generatorCount
        } ${generatorQuestionType} question(s) successfully.`,

        {
          duration: 6000,
        }

      )

      await load()

    } catch (err) {

      console.error(
        'AI question generation error:',
        err
      )

      toast.error(

        err.response?.data?.detail ||

        err.response?.data?.message ||

        'AI question generation failed.',

        {
          duration: 7000,
        }

      )

    } finally {

      setGenerating(false)

    }

  }


  // ==========================================================
  // RENDER
  // ==========================================================

  return (

    <div className="space-y-6">

      {/* ======================================================
          PAGE HEADER
      ====================================================== */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div>

          <h1 className="page-title">
            Manage Assessments
          </h1>

          <p className="page-sub">
            Create assessments, manage questions and
            generate AI-powered coding and debugging
            questions using Gemini.
          </p>

        </div>

        <div className="flex flex-wrap gap-2">

          <button
            className="btn-secondary"
            onClick={load}
            disabled={
              loading ||
              generating
            }
          >

            <RefreshCw
              className="h-4 w-4"
            />

            Refresh

          </button>


          <button
            className="btn-primary"
            onClick={() =>
              setShowForm(
                !showForm
              )
            }
          >

            <Plus
              className="h-4 w-4"
            />

            New assessment

          </button>

        </div>

      </div>


      {/* ======================================================
          AI GENERATOR
      ====================================================== */}

      <div className="card overflow-hidden">

        {/* HEADER */}

        <div className="border-b border-gray-100 bg-gradient-to-r from-indigo-50 via-white to-cyan-50 p-6">

          <div className="flex items-start gap-4">

            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-indigo-100">

              <Sparkles
                className="h-6 w-6 text-indigo-600"
              />

            </div>

            <div>

              <h2 className="text-xl font-semibold text-gray-900">

                AI Coding & Debugging Generator

              </h2>

              <p className="mt-1 text-sm text-gray-600">

                Select the assessment first.
                Generated questions will be saved
                directly inside that assessment.

              </p>

            </div>

          </div>

        </div>


        {/* GENERATOR BODY */}

        <div className="p-6">

          <div className="grid gap-5 lg:grid-cols-2">

            {/* ------------------------------------------------
                ASSESSMENT
            ------------------------------------------------ */}

            <div>

              <label className="label-field">

                Assessment

              </label>

              <div className="relative">

                <select
                  className="input-field pr-10"
                  value={
                    generatorAssessmentId
                  }
                  onChange={e =>
                    setGeneratorAssessmentId(
                      e.target.value
                    )
                  }
                >

                  <option value="">
                    Select assessment...
                  </option>

                  {assessments.map(
                    assessment => (

                      <option
                        key={
                          assessment.id
                        }
                        value={
                          assessment.id
                        }
                      >

                        {assessment.title}

                        {assessment.skill_name
                          ? ` — ${assessment.skill_name}`
                          : ''}

                      </option>

                    )
                  )}

                </select>

                <ChevronDown
                  className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400"
                />

              </div>

              {selectedAssessment && (

                <p className="mt-2 text-xs text-gray-500">

                  Selected:

                  {' '}

                  <span className="font-semibold text-gray-700">

                    {selectedAssessment.title}

                  </span>

                </p>

              )}

            </div>


            {/* ------------------------------------------------
                PROGRAMMING LANGUAGE
            ------------------------------------------------ */}

            <div>

              <label className="label-field">

                Programming Language

              </label>

              <div className="relative">

                <select
                  className="input-field pr-10"
                  value={
                    generatorLanguage
                  }
                  onChange={e =>
                    setGeneratorLanguage(
                      e.target.value
                    )
                  }
                >

                  {PROGRAMMING_LANGUAGES.map(
                    language => (

                      <option
                        key={
                          language.value
                        }
                        value={
                          language.value
                        }
                      >

                        {language.label}

                      </option>

                    )
                  )}

                </select>

                <ChevronDown
                  className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400"
                />

              </div>

            </div>


            {/* ------------------------------------------------
                QUESTION TYPE
            ------------------------------------------------ */}

            <div>

              <label className="label-field">

                Question Type

              </label>

              <div className="grid grid-cols-2 gap-3">

                {QUESTION_TYPES.map(
                  type => {

                    const Icon =
                      type.icon

                    const active =
                      generatorQuestionType ===
                      type.value

                    return (

                      <button
                        key={
                          type.value
                        }
                        type="button"
                        onClick={() =>
                          setGeneratorQuestionType(
                            type.value
                          )
                        }
                        className={[
                          'rounded-xl border p-4 text-left transition',
                          active
                            ? 'border-indigo-500 bg-indigo-50 ring-2 ring-indigo-100'
                            : 'border-gray-200 bg-white hover:border-gray-300',
                        ].join(' ')}
                      >

                        <div className="flex items-center gap-2">

                          <Icon
                            className={[
                              'h-5 w-5',
                              active
                                ? 'text-indigo-600'
                                : 'text-gray-500',
                            ].join(' ')}
                          />

                          <span className="font-semibold">

                            {type.label}

                          </span>

                        </div>

                        <p className="mt-1 text-xs text-gray-500">

                          {type.description}

                        </p>

                      </button>

                    )

                  }
                )}

              </div>

            </div>


            {/* ------------------------------------------------
                DIFFICULTY
            ------------------------------------------------ */}

            <div>

              <label className="label-field">

                Difficulty

              </label>

              <div className="relative">

                <select
                  className="input-field pr-10"
                  value={
                    generatorDifficulty
                  }
                  onChange={e =>
                    setGeneratorDifficulty(
                      e.target.value
                    )
                  }
                >

                  {DIFFICULTIES.map(
                    difficulty => (

                      <option
                        key={
                          difficulty.value
                        }
                        value={
                          difficulty.value
                        }
                      >

                        {difficulty.label}

                      </option>

                    )
                  )}

                </select>

                <ChevronDown
                  className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400"
                />

              </div>

            </div>


            {/* ------------------------------------------------
                NUMBER OF QUESTIONS
            ------------------------------------------------ */}

            <div>

              <label className="label-field">

                Number of Questions

              </label>

              <input
                type="number"
                min="1"
                max="20"
                className="input-field"
                value={
                  generatorCount
                }
                onChange={e =>
                  setGeneratorCount(
                    e.target.value
                  )
                }
              />

              <p className="mt-1 text-xs text-gray-500">

                Recommended: 2 coding or
                2 debugging questions.

              </p>

            </div>


            {/* ------------------------------------------------
                GENERATE BUTTON
            ------------------------------------------------ */}

            <div className="flex items-end">

              <button
                type="button"
                className="btn-primary w-full"
                onClick={
                  generateAIQuestions
                }
                disabled={
                  generating ||
                  loading
                }
              >

                {generating ? (

                  <>

                    <Loader2
                      className="h-4 w-4 animate-spin"
                    />

                    Generating with Gemini...

                  </>

                ) : (

                  <>

                    <Sparkles
                      className="h-4 w-4"
                    />

                    Generate Questions

                  </>

                )}

              </button>

            </div>

          </div>


          {/* ==================================================
              GENERATOR SUMMARY
          ================================================== */}

          <div className="mt-6 rounded-xl border border-indigo-100 bg-indigo-50/60 p-4">

            <div className="flex flex-wrap items-center gap-2 text-sm">

              <span className="font-semibold text-indigo-900">

                Generation target:

              </span>

              <span className="rounded-full bg-white px-3 py-1 text-indigo-700">

                {generatorCount || 0}
                {' '}
                {generatorQuestionType}

              </span>

              <span className="rounded-full bg-white px-3 py-1 text-indigo-700">

                {generatorLanguage}

              </span>

              <span className="rounded-full bg-white px-3 py-1 text-indigo-700">

                {generatorDifficulty}

              </span>

              {selectedAssessment && (

                <span className="rounded-full bg-white px-3 py-1 text-indigo-700">

                  → {selectedAssessment.title}

                </span>

              )}

            </div>

          </div>

        </div>

      </div>


      {/* ======================================================
          CREATE ASSESSMENT FORM
      ====================================================== */}

      {showForm && (

        <form
          onSubmit={submit}
          className="card space-y-4 p-6"
        >

          <h2 className="text-lg font-semibold">

            Create New Assessment

          </h2>


          <div className="grid gap-4 sm:grid-cols-2">

            <div>

              <label className="label-field">
                Title
              </label>

              <input
                className="input-field"
                value={form.title}
                onChange={e =>
                  setForm(prev => ({
                    ...prev,
                    title:
                      e.target.value,
                  }))
                }
                required
              />

            </div>


            <div>

              <label className="label-field">
                Skill
              </label>

              <select
                className="input-field"
                value={
                  form.skill_id
                }
                onChange={e =>
                  setForm(prev => ({
                    ...prev,
                    skill_id:
                      e.target.value,
                  }))
                }
                required
              >

                <option value="">
                  Select skill...
                </option>

                {skills.map(skill => (

                  <option
                    key={skill.id}
                    value={skill.id}
                  >

                    {skill.name}

                  </option>

                ))}

              </select>

            </div>


            <div>

              <label className="label-field">
                Difficulty
              </label>

              <select
                className="input-field"
                value={
                  form.difficulty
                }
                onChange={e =>
                  setForm(prev => ({
                    ...prev,
                    difficulty:
                      e.target.value,
                  }))
                }
              >

                <option value="beginner">
                  Beginner
                </option>

                <option value="intermediate">
                  Intermediate
                </option>

                <option value="advanced">
                  Advanced
                </option>

              </select>

            </div>


            <div>

              <label className="label-field">
                Duration (minutes)
              </label>

              <input
                type="number"
                min="1"
                className="input-field"
                value={
                  form.duration_minutes
                }
                onChange={e =>
                  setForm(prev => ({
                    ...prev,
                    duration_minutes:
                      e.target.value,
                  }))
                }
                required
              />

            </div>

          </div>


          <div>

            <label className="label-field">
              Description
            </label>

            <textarea
              className="input-field"
              rows={2}
              value={
                form.description
              }
              onChange={e =>
                setForm(prev => ({
                  ...prev,
                  description:
                    e.target.value,
                }))
              }
            />

          </div>


          {/* MANUAL QUESTIONS */}

          <div>

            <div className="flex items-center justify-between">

              <label className="label-field mb-0">

                Questions

              </label>

              <button
                type="button"
                className="btn-secondary text-xs"
                onClick={
                  addQuestion
                }
              >

                <Plus
                  className="h-3.5 w-3.5"
                />

                Add question

              </button>

            </div>


            <div className="mt-3 space-y-4">

              {form.questions.map(
                (question, idx) => (

                  <div
                    key={idx}
                    className="rounded-xl bg-gray-50 p-4"
                  >

                    <div className="flex items-center justify-between">

                      <p className="text-xs font-semibold text-gray-500">

                        Question {idx + 1}

                      </p>

                      <button
                        type="button"
                        onClick={() =>
                          removeQuestion(
                            idx
                          )
                        }
                        className="text-gray-400 hover:text-red-500"
                        disabled={
                          form.questions.length ===
                          1
                        }
                      >

                        <Trash2
                          className="h-3.5 w-3.5"
                        />

                      </button>

                    </div>


                    <input
                      className="input-field mt-2"
                      placeholder="Question text"
                      value={
                        question.question_text
                      }
                      onChange={e =>
                        updateQuestion(
                          idx,
                          'question_text',
                          e.target.value
                        )
                      }
                      required
                    />


                    <div className="mt-2 grid gap-2 sm:grid-cols-2">

                      {[
                        'a',
                        'b',
                        'c',
                        'd',
                      ].map(option => (

                        <input
                          key={option}
                          className="input-field"
                          placeholder={`Option ${option.toUpperCase()}`}
                          value={
                            question[
                              `option_${option}`
                            ]
                          }
                          onChange={e =>
                            updateQuestion(
                              idx,
                              `option_${option}`,
                              e.target.value
                            )
                          }
                          required
                        />

                      ))}

                    </div>


                    <div className="mt-2 grid gap-2 sm:grid-cols-2">

                      <select
                        className="input-field"
                        value={
                          question.correct_option
                        }
                        onChange={e =>
                          updateQuestion(
                            idx,
                            'correct_option',
                            e.target.value
                          )
                        }
                      >

                        <option value="A">
                          Correct: A
                        </option>

                        <option value="B">
                          Correct: B
                        </option>

                        <option value="C">
                          Correct: C
                        </option>

                        <option value="D">
                          Correct: D
                        </option>

                      </select>


                      <input
                        className="input-field"
                        placeholder="Explanation"
                        value={
                          question.explanation
                        }
                        onChange={e =>
                          updateQuestion(
                            idx,
                            'explanation',
                            e.target.value
                          )
                        }
                      />

                    </div>

                  </div>

                )
              )}

            </div>

          </div>


          <div className="flex gap-3">

            <button
              type="submit"
              className="btn-primary"
              disabled={
                creating
              }
            >

              {creating ? (

                <>

                  <Loader2
                    className="h-4 w-4 animate-spin"
                  />

                  Creating...

                </>

              ) : (

                'Save assessment'

              )}

            </button>


            <button
              type="button"
              className="btn-secondary"
              onClick={() => {

                setShowForm(false)

                setForm(
                  emptyForm()
                )

              }}
            >

              Cancel

            </button>

          </div>

        </form>

      )}


      {/* ======================================================
          EXISTING ASSESSMENTS
      ====================================================== */}

      <div className="space-y-4">

        <div className="flex items-center justify-between">

          <h2 className="text-lg font-semibold">

            Existing Assessments

          </h2>

          <span className="text-sm text-gray-500">

            {assessments.length}
            {' '}
            assessments

          </span>

        </div>


        {loading ? (

          <div className="card flex items-center justify-center gap-2 p-8">

            <Loader2
              className="h-5 w-5 animate-spin"
            />

            Loading assessments...

          </div>

        ) : assessments.length === 0 ? (

          <div className="card p-8 text-center">

            <BookOpen
              className="mx-auto mb-2 h-8 w-8 text-gray-400"
            />

            <p className="font-medium">

              No assessments found.

            </p>

            <p className="mt-1 text-sm text-gray-500">

              Create your first assessment
              using the button above.

            </p>

          </div>

        ) : (

          <div className="grid gap-4">

            {assessments.map(
              assessment => (

                <div
                  key={
                    assessment.id
                  }
                  className="card space-y-4 p-5"
                >

                  <div className="flex flex-wrap items-start justify-between gap-3">

                    <div>

                      <h3 className="font-semibold text-gray-900">

                        {assessment.title}

                      </h3>

                      <p className="mt-1 text-sm text-gray-500">

                        Skill:

                        {' '}

                        {assessment.skill_name ||
                          'Not specified'}

                      </p>

                      {assessment.description && (

                        <p className="mt-2 text-sm text-gray-600">

                          {assessment.description}

                        </p>

                      )}

                    </div>


                    <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">

                      {assessment.difficulty}

                    </span>

                  </div>


                  <div className="flex flex-wrap gap-4 text-sm text-gray-600">

                    <span>

                      <BookOpen
                        className="mr-1 inline h-4 w-4"
                      />

                      {assessment.total_questions ??
                        0}

                      {' '}
                      active questions

                    </span>


                    <span>

                      Duration:

                      {' '}

                      {assessment.duration_minutes}

                      {' '}

                      minutes

                    </span>

                  </div>


                  <div className="flex flex-wrap items-center gap-3 border-t border-gray-100 pt-3">

                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={() => {

                        setGeneratorAssessmentId(
                          String(
                            assessment.id
                          )
                        )

                        if (
                          assessment.skill_name
                        ) {

                          const normalized =
                            assessment.skill_name
                              .toLowerCase()

                          if (
                            normalized.includes(
                              'python'
                            )
                          ) {
                            setGeneratorLanguage(
                              'Python'
                            )
                          } else if (
                            normalized.includes(
                              'java'
                            ) &&
                            !normalized.includes(
                              'javascript'
                            )
                          ) {
                            setGeneratorLanguage(
                              'Java'
                            )
                          } else if (
                            normalized.includes(
                              'c++'
                            )
                          ) {
                            setGeneratorLanguage(
                              'C++'
                            )
                          } else if (
                            normalized.includes(
                              'javascript'
                            )
                          ) {
                            setGeneratorLanguage(
                              'JavaScript'
                            )
                          } else if (
                            normalized.includes(
                              'sql'
                            ) ||
                            normalized.includes(
                              'dbms'
                            )
                          ) {
                            setGeneratorLanguage(
                              'SQL'
                            )
                          }

                        }

                        window.scrollTo({
                          top: 0,
                          behavior:
                            'smooth',
                        })

                      }}
                    >

                      <Sparkles
                        className="h-4 w-4"
                      />

                      Generate AI Questions

                    </button>


                    <span className="text-xs text-gray-500">

                      Generate directly
                      into this assessment

                    </span>

                  </div>

                </div>

              )
            )}

          </div>

        )}

      </div>

    </div>

  )

}