/**
 * IPO status is derived here from the dates, never stored, so it is correct on any day
 * regardless of when the data was collected. All comparisons use the calendar date in IST.
 */

export const STATUSES = ['Open', 'Upcoming', 'Closed', 'Listed']

const IST_DATE = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'Asia/Kolkata',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
})

/** Today's date in IST as YYYY-MM-DD (ISO dates compare correctly as strings). */
export function todayIST(now = new Date()) {
  return IST_DATE.format(now)
}

/**
 * Upcoming: before the open date (or no dates announced yet)
 * Open:     open date through close date, inclusive
 * Closed:   after the close date, before listing
 * Listed:   on or after the listing date
 */
export function deriveStatus(ipo, today) {
  const { open_date: open, close_date: close, listing_date: listing } = ipo
  if (listing && today >= listing) return 'Listed'
  if (close && today > close) return 'Closed'
  if (open && today >= open) return 'Open'
  return 'Upcoming'
}

const RANK = { Open: 0, Upcoming: 1, Closed: 2, Listed: 3 }

/** Most actionable first: open (closing soonest), upcoming (opening soonest), closed, then listed (newest). */
export function compareByStatus(a, b) {
  if (a.status !== b.status) return RANK[a.status] - RANK[b.status]
  const key = {
    Open: (i) => i.close_date,
    Upcoming: (i) => i.open_date,
    Closed: (i) => i.listing_date,
    Listed: (i) => i.listing_date,
  }[a.status]
  const x = key(a) ?? '9999-12-31'
  const y = key(b) ?? '9999-12-31'
  const order = x < y ? -1 : x > y ? 1 : 0
  return a.status === 'Listed' ? -order : order
}
