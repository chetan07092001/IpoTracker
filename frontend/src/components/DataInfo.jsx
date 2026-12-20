import { formatDateTime, hoursSince } from '../utils/format.js'

const LABELS = { ipo_feed: 'IPO data', gmp_feed: 'GMP data' }
const FRESH_HOURS = 30

function HealthRow({ name, health }) {
  const age = health.last_success ? hoursSince(health.last_success) : null
  const state = health.last_error ? 'error' : age != null && age <= FRESH_HOURS ? 'ok' : 'stale'
  const text = { ok: 'OK', stale: 'Not refreshed recently', error: 'Last refresh failed' }[state]
  const icon = { ok: '✓', stale: '!', error: '✕' }[state]

  return (
    <li className="health">
      <span className={`health__state health__state--${state}`}>
        <span aria-hidden="true">{icon}</span> {LABELS[name] ?? name}: {text}
      </span>
      <span className="muted">
        Last success: {health.last_success ? formatDateTime(health.last_success) : 'never'}
        {health.source_updated_at && <> · source updated {formatDateTime(health.source_updated_at)}</>}
        {health.note && <> · {health.note}</>}
      </span>
      {health.last_error && <span className="health__error">{health.last_error}</span>}
    </li>
  )
}

export default function DataInfo({ snapshot }) {
  return (
    <section className="panel" aria-labelledby="data-info-title">
      <h2 id="data-info-title" className="panel__title">
        Data sources
      </h2>
      <ul className="health-list">
        {Object.entries(snapshot.source_health ?? {}).map(([name, health]) => (
          <HealthRow key={name} name={name} health={health} />
        ))}
      </ul>
      <ul className="attribution">
        {snapshot.attribution?.map((line) => (
          <li key={line}>{line}</li>
        ))}
      </ul>
    </section>
  )
}
