export default function AssessmentQuestion({ question, index, total, selected, onSelect }) {
  const options = [
    { key: 'A', text: question.option_a },
    { key: 'B', text: question.option_b },
    { key: 'C', text: question.option_c },
    { key: 'D', text: question.option_d },
  ]
  return (
    <div className="card p-6">
      <p className="text-xs font-medium text-brand-600">Question {index + 1} of {total}</p>
      <h3 className="mt-2 text-base font-semibold text-gray-900">{question.question_text}</h3>
      <div className="mt-5 space-y-3">
        {options.map(opt => (
          <button
            key={opt.key}
            onClick={() => onSelect(opt.key)}
            className={`w-full rounded-xl border px-4 py-3 text-left text-sm transition ${
              selected === opt.key
                ? 'border-brand-500 bg-brand-50 text-brand-800 font-medium'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <span className="mr-2 font-semibold">{opt.key}.</span>{opt.text}
          </button>
        ))}
      </div>
    </div>
  )
}
