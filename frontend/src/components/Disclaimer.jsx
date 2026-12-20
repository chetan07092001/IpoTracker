export default function Disclaimer() {
  return (
    <section className="panel disclaimer" aria-labelledby="disclaimer-title">
      <h2 id="disclaimer-title" className="panel__title">
        Disclaimer
      </h2>
      <p>
        Personal research tool, not investment advice. IPO facts come from a third-party feed that links to SEBI and
        exchange filings; always verify against the offer document and NSE/BSE.
      </p>
      <p>
        <strong>Grey Market Premium (GMP) is unofficial, unregulated and speculative.</strong> The estimated listing price
        is simple arithmetic (base price + GMP), not a prediction. Missing GMP is shown as N/A, never zero.
      </p>
    </section>
  )
}
