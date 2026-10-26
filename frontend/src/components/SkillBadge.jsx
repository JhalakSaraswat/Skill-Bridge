export default function SkillBadge({ name, level, verified }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-gray-200 bg-white px-3 py-1 text-xs font-medium text-gray-700">
      {name}
      {typeof level === 'number' && (
        <span className="rounded-full bg-brand-50 px-1.5 py-0.5 text-[10px] font-semibold text-brand-700">
          Lv {level}
        </span>
      )}
      {verified && <span className="text-teal-600" title="Verified">✓</span>}
    </span>
  )
}
