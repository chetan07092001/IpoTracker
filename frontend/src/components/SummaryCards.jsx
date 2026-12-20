import StatusBadge from './StatusBadge.jsx'

const CARDS = [
  { key: 'All', label: 'Total IPOs' },
  { key: 'Open', label: 'Open now' },
  { key: 'Upcoming', label: 'Upcoming' },
  { key: 'Closed', label: 'Closed, awaiting listing' },
]

/** KPI row. Each tile is also a shortcut that applies its status filter. */
export default function SummaryCards({ counts, activeStatus, onSelect }) {
  return (
    <section className="summary" aria-label="Summary">
      {CARDS.map(({ key, label }) => (
        <button
          key={key}
          type="button"
          className={`stat${activeStatus === key ? ' stat--active' : ''}`}
          aria-pressed={activeStatus === key}
          onClick={() => onSelect(key)}
        >
          <span className="stat__label">
            {key !== 'All' && <StatusBadge status={key} iconOnly />}
            {label}
          </span>
          <span className="stat__value">{counts[key] ?? 0}</span>
        </button>
      ))}
    </section>
  )
}
