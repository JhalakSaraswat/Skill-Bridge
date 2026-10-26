import { matchCategoryColor } from '../utils/formatters'

export default function MatchScoreCard({ score, category }) {
  if (score === null || score === undefined) return null
  return (
    <div className="flex items-center gap-3">
      <div className="relative h-14 w-14 shrink-0">
        <svg viewBox="0 0 36 36" className="h-14 w-14 -rotate-90">
          <path className="text-gray-200" stroke="currentColor" strokeWidth="3.5" fill="none"
            d="M18 2.5 a15.5 15.5 0 0 1 0 31 a15.5 15.5 0 0 1 0 -31" />
          <path className="text-brand-600" stroke="currentColor" strokeWidth="3.5" fill="none"
            strokeDasharray={`${score}, 100`} strokeLinecap="round"
            d="M18 2.5 a15.5 15.5 0 0 1 0 31 a15.5 15.5 0 0 1 0 -31" />
        </svg>
        <span className="absolute inset-0 flex items-center justify-center text-xs font-bold text-gray-800">
          {Math.round(score)}%
        </span>
      </div>
      <span className={`badge ${matchCategoryColor(category)}`}>
        {category ? category[0].toUpperCase() + category.slice(1) : ''} match
      </span>
    </div>
  )
}
