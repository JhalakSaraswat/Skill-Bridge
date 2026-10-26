import { STATUS_COLORS, formatStatus } from '../utils/formatters'

export default function StatusBadge({ status }) {
  const cls = STATUS_COLORS[status] || 'bg-gray-100 text-gray-600'
  return <span className={`badge ${cls}`}>{formatStatus(status)}</span>
}
