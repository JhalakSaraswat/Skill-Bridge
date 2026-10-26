const LABELS = {
  public_to_verified_companies: { text: 'Public to verified companies', cls: 'bg-emerald-100 text-emerald-700' },
  visible_after_application_only: { text: 'Visible after application', cls: 'bg-amber-100 text-amber-700' },
  private: { text: 'Private', cls: 'bg-gray-200 text-gray-700' },
}

export default function PrivacyBadge({ mode }) {
  const meta = LABELS[mode] || LABELS.private
  return <span className={`badge ${meta.cls}`}>{meta.text}</span>
}
