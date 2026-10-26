export function formatDate(dateStr) {
  if (!dateStr) return '—'
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' })
}

export function formatStatus(status) {
  if (!status) return ''
  return status.split('_').map(w => w[0].toUpperCase() + w.slice(1)).join(' ')
}

export const STATUS_COLORS = {
  applied: 'bg-blue-100 text-blue-700',
  shortlisted: 'bg-indigo-100 text-indigo-700',
  assessment: 'bg-purple-100 text-purple-700',
  interview: 'bg-amber-100 text-amber-700',
  selected: 'bg-emerald-100 text-emerald-700',
  rejected: 'bg-red-100 text-red-700',
  withdrawn: 'bg-gray-100 text-gray-600',
  internship_completed: 'bg-teal-100 text-teal-700',
  draft: 'bg-gray-100 text-gray-600',
  active: 'bg-emerald-100 text-emerald-700',
  closed: 'bg-gray-100 text-gray-600',
}

export function matchCategoryColor(category) {
  if (category === 'strong') return 'bg-emerald-100 text-emerald-700'
  if (category === 'moderate') return 'bg-amber-100 text-amber-700'
  return 'bg-red-100 text-red-700'
}
