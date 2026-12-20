import { formatDateTime, formatINR, formatSignedINR, formatSignedPercent, hoursSince } from '../utils/format.js'

const STALE_AFTER_HOURS = 36

/** Unofficial GMP as sourced. Missing GMP is shown as N/A, never as zero. */
export default function GmpCell({ gmp }) {
  if (!gmp) return <span className="na">N/A</span>

  const direction = gmp.value > 0 ? 'up' : gmp.value < 0 ? 'down' : 'flat'
  const age = hoursSince(gmp.updated_at)
  const stale = age != null && age > STALE_AFTER_HOURS
  const range = gmp.min != null && gmp.max != null ? `${formatINR(gmp.min)}–${formatINR(gmp.max)}` : null

  const details = [
    range && `Range ${range}${gmp.trackers ? ` across ${gmp.trackers} trackers` : ''}`,
    gmp.base_price != null && `Base: ${gmp.base_price_label} ${formatINR(gmp.base_price)}`,
    `Source: ${gmp.source}, ${formatDateTime(gmp.updated_at)}`,
    'Unofficial and speculative — not a listing price prediction.',
  ].filter(Boolean)

  return (
    <div className="gmp" title={details.join('\n')}>
      <span className={`gmp__value gmp__value--${direction}`}>
        {formatSignedINR(gmp.value)}
        {gmp.percent != null && <span className="gmp__pct"> ({formatSignedPercent(gmp.percent)})</span>}
      </span>
      {gmp.estimated_listing_price != null && (
        <span className="gmp__meta">Est. {formatINR(gmp.estimated_listing_price)} (indicative)</span>
      )}
      <a className={`gmp__meta${stale ? ' gmp__meta--stale' : ''}`} href={gmp.source_url} target="_blank" rel="noreferrer">
        {stale ? 'Stale · ' : ''}
        {gmp.source}, {formatDateTime(gmp.updated_at)}
      </a>
    </div>
  )
}
