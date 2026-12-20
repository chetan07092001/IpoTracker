import { formatDateTime } from '../utils/format.js'

export default function Header({ generatedAt, onReload, loading }) {
  return (
    <header className="header">
      <div>
        <h1 className="header__title">Indian IPO Tracker</h1>
        <p className="header__subtitle">Mainboard &amp; SME IPOs · personal research dashboard</p>
      </div>
      <div className="header__meta">
        {generatedAt && (
          <span className="muted">
            Last refreshed <time dateTime={generatedAt}>{formatDateTime(generatedAt)}</time>
          </span>
        )}
        <button type="button" className="button" onClick={onReload} disabled={loading}>
          {loading ? 'Loading…' : 'Reload'}
        </button>
      </div>
    </header>
  )
}
