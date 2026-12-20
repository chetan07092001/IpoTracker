const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

/** '2026-12-22' -> '22 Dec 2026'. Parsed by parts so the browser time zone cannot shift the day. */
export function formatDate(iso) {
  if (!iso) return null
  const [y, m, d] = iso.split('-').map(Number)
  return `${d} ${MONTHS[m - 1]} ${y}`
}

const DATE_TIME = new Intl.DateTimeFormat('en-IN', {
  timeZone: 'Asia/Kolkata',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
})

/** ISO timestamp -> '21 Dec 2026, 1:09 am IST'. */
export function formatDateTime(iso) {
  if (!iso) return null
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? iso : `${DATE_TIME.format(date)} IST`
}

export function hoursSince(iso, now = new Date()) {
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? null : (now - date) / 3_600_000
}

const INR = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 })

export function formatINR(value) {
  return value == null ? null : `₹${INR.format(value)}`
}

/** Signed rupee amount with a real minus sign: +₹266, −₹5, ₹0. */
export function formatSignedINR(value) {
  if (value == null) return null
  const sign = value > 0 ? '+' : value < 0 ? '−' : ''
  return `${sign}₹${INR.format(Math.abs(value))}`
}

export function formatSignedPercent(value) {
  if (value == null) return null
  const sign = value > 0 ? '+' : value < 0 ? '−' : ''
  return `${sign}${Math.abs(value).toFixed(2)}%`
}

export function formatPriceBand(ipo) {
  const { price_band_min: min, price_band_max: max } = ipo
  if (min == null && max == null) return null
  if (min == null || max == null || min === max) return formatINR(min ?? max)
  return `₹${INR.format(min)}–${INR.format(max)}`
}

export function formatNumber(value) {
  return value == null ? null : INR.format(value)
}
