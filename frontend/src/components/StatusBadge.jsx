// Each status pairs a distinct shape with its label, so it never relies on color alone.
const ICONS = { Open: '▶', Upcoming: '◷', Closed: '■', Listed: '✓' }

export default function StatusBadge({ status, iconOnly = false }) {
  const icon = (
    <span className={`status-icon status-icon--${status.toLowerCase()}`} aria-hidden="true">
      {ICONS[status]}
    </span>
  )
  if (iconOnly) return icon
  return (
    <span className="status">
      {icon}
      {status}
    </span>
  )
}
