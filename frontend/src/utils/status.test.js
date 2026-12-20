import assert from 'node:assert/strict'
import { test } from 'node:test'
import { compareByStatus, deriveStatus, todayIST } from './status.js'

const ipo = { open_date: '2026-12-22', close_date: '2026-12-24', listing_date: '2026-12-30' }

test('status follows the date window', () => {
  assert.equal(deriveStatus(ipo, '2026-12-21'), 'Upcoming')
  assert.equal(deriveStatus(ipo, '2026-12-22'), 'Open') // open day
  assert.equal(deriveStatus(ipo, '2026-12-24'), 'Open') // close day still open
  assert.equal(deriveStatus(ipo, '2026-12-25'), 'Closed')
  assert.equal(deriveStatus(ipo, '2026-12-30'), 'Listed') // listing day
})

test('missing dates degrade safely', () => {
  assert.equal(deriveStatus({}, '2026-12-21'), 'Upcoming')
  assert.equal(deriveStatus({ open_date: '2026-12-01' }, '2026-12-21'), 'Open')
  assert.equal(deriveStatus({ close_date: '2026-12-01' }, '2026-12-21'), 'Closed')
})

test('todayIST uses the Indian calendar date, not UTC', () => {
  // 20:00 UTC on 21 Dec is 01:30 IST on 22 Dec.
  assert.equal(todayIST(new Date('2026-12-21T20:00:00Z')), '2026-12-22')
  // 18:29 UTC is 23:59 IST, still the same day.
  assert.equal(todayIST(new Date('2026-12-21T18:29:00Z')), '2026-12-21')
})

test('sort puts actionable IPOs first', () => {
  const rows = [
    { status: 'Listed', listing_date: '2026-11-01' },
    { status: 'Upcoming', open_date: '2026-12-29' },
    { status: 'Listed', listing_date: '2026-12-18' },
    { status: 'Open', close_date: '2026-12-24' },
    { status: 'Upcoming', open_date: '2026-12-22' },
    { status: 'Open', close_date: '2026-12-22' },
  ]
  const sorted = rows.toSorted(compareByStatus)
  assert.deepEqual(
    sorted.map((r) => [r.status, r.close_date ?? r.open_date ?? r.listing_date]),
    [
      ['Open', '2026-12-22'],
      ['Open', '2026-12-24'],
      ['Upcoming', '2026-12-22'],
      ['Upcoming', '2026-12-29'],
      ['Listed', '2026-12-18'],
      ['Listed', '2026-11-01'],
    ],
  )
})
