import GmpCell from './GmpCell.jsx'
import StatusBadge from './StatusBadge.jsx'
import { formatDate, formatNumber, formatPriceBand } from '../utils/format.js'

const NA = <span className="na">N/A</span>

function show(value) {
  return value ?? NA
}

export default function IpoTable({ ipos }) {
  if (ipos.length === 0) {
    return <p className="empty">No IPOs match these filters.</p>
  }

  return (
    <div className="table-wrap">
      <table className="ipo-table">
        <thead>
          <tr>
            <th scope="col">Company</th>
            <th scope="col">Category</th>
            <th scope="col">Status</th>
            <th scope="col">Open</th>
            <th scope="col">Close</th>
            <th scope="col">Listing</th>
            <th scope="col" className="num">Price band</th>
            <th scope="col" className="num">Lot size</th>
            <th scope="col" className="num">Subscribed</th>
            <th scope="col" className="num">GMP (unofficial)</th>
          </tr>
        </thead>
        <tbody>
          {ipos.map((ipo) => (
            <tr key={ipo.id}>
              <th scope="row" className="company">
                <span className="company__name">{ipo.name}</span>
                <span className="company__meta">
                  {[ipo.brand, ipo.symbol, ipo.exchanges?.join(' · ')].filter(Boolean).join(' · ')}
                  {ipo.prospectus_url && (
                    <>
                      {' · '}
                      <a href={ipo.prospectus_url} target="_blank" rel="noreferrer">
                        Offer document
                      </a>
                    </>
                  )}
                </span>
              </th>
              <td data-label="Category">{ipo.category}</td>
              <td data-label="Status">
                <StatusBadge status={ipo.status} />
              </td>
              <td data-label="Open">{show(formatDate(ipo.open_date))}</td>
              <td data-label="Close">{show(formatDate(ipo.close_date))}</td>
              <td data-label="Listing">
                {ipo.listing_date ? (
                  <>
                    {formatDate(ipo.listing_date)}
                    {ipo.listing_date_expected && ipo.status !== 'Listed' && <span className="muted"> (exp.)</span>}
                  </>
                ) : (
                  NA
                )}
              </td>
              <td data-label="Price band" className="num">
                {show(formatPriceBand(ipo))}
              </td>
              <td data-label="Lot size" className="num">
                {show(formatNumber(ipo.lot_size))}
              </td>
              <td data-label="Subscribed" className="num">
                {ipo.subscription != null ? `${ipo.subscription}×` : NA}
              </td>
              <td data-label="GMP (unofficial)" className="num">
                <GmpCell gmp={ipo.gmp} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
