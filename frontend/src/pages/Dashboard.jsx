import { useCallback, useEffect, useMemo, useState } from 'react'
import DataInfo from '../components/DataInfo.jsx'
import Disclaimer from '../components/Disclaimer.jsx'
import FilterTabs from '../components/FilterTabs.jsx'
import Header from '../components/Header.jsx'
import IpoTable from '../components/IpoTable.jsx'
import SearchBar from '../components/SearchBar.jsx'
import SummaryCards from '../components/SummaryCards.jsx'
import { fetchSnapshot } from '../services/ipoApi.js'
import { compareByStatus, deriveStatus, STATUSES, todayIST } from '../utils/status.js'

const CATEGORIES = ['All', 'Mainboard', 'SME']

function matchesQuery(ipo, query) {
  if (!query) return true
  const haystack = [ipo.name, ipo.brand, ipo.symbol, ipo.nse_symbol, ipo.bse_symbol].filter(Boolean).join(' ')
  return haystack.toLowerCase().includes(query)
}

export default function Dashboard() {
  const [snapshot, setSnapshot] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const [today, setToday] = useState(todayIST)
  const [category, setCategory] = useState('All')
  const [status, setStatus] = useState('All')
  const [query, setQuery] = useState('')

  const load = useCallback(
    () =>
      fetchSnapshot()
        .then((data) => {
          setSnapshot(data)
          setError(null)
          setToday(todayIST())
        })
        .catch((err) => setError(err.message))
        .finally(() => setLoading(false)),
    [],
  )

  const reload = () => {
    setLoading(true)
    load()
  }

  useEffect(() => {
    load()
  }, [load])

  // Keep derived statuses correct if the page stays open past midnight IST.
  useEffect(() => {
    const timer = setInterval(() => setToday(todayIST()), 60_000)
    return () => clearInterval(timer)
  }, [])

  const withStatus = useMemo(
    () => (snapshot?.ipos ?? []).map((ipo) => ({ ...ipo, status: deriveStatus(ipo, today) })),
    [snapshot, today],
  )

  const inCategory = useMemo(
    () => withStatus.filter((ipo) => category === 'All' || ipo.category === category),
    [withStatus, category],
  )

  const counts = useMemo(() => {
    const result = { All: inCategory.length }
    for (const ipo of inCategory) result[ipo.status] = (result[ipo.status] ?? 0) + 1
    return result
  }, [inCategory])

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase()
    return inCategory
      .filter((ipo) => (status === 'All' || ipo.status === status) && matchesQuery(ipo, q))
      .sort(compareByStatus)
  }, [inCategory, status, query])

  return (
    <div className="page">
      <Header generatedAt={snapshot?.generated_at} onReload={reload} loading={loading} />

      {error && (
        <div className="alert" role="alert">
          <strong>Could not load data.</strong> {error}
          {snapshot && ' Showing the last loaded data.'}
        </div>
      )}

      {!snapshot && loading && <p className="empty">Loading IPO data…</p>}

      {snapshot && (
        <main>
          <SummaryCards counts={counts} activeStatus={status} onSelect={setStatus} />

          <div className="toolbar">
            <FilterTabs label="Category" options={CATEGORIES} value={category} onChange={setCategory} />
            <FilterTabs label="Status" options={['All', ...STATUSES]} value={status} onChange={setStatus} />
            <SearchBar value={query} onChange={setQuery} />
          </div>

          <p className="muted result-count" aria-live="polite">
            Showing {visible.length} of {inCategory.length} IPOs · status as of {today} (IST)
          </p>

          <IpoTable ipos={visible} />

          <div className="panels">
            <DataInfo snapshot={snapshot} />
            <Disclaimer />
          </div>
        </main>
      )}
    </div>
  )
}
