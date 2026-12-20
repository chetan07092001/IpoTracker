export default function SearchBar({ value, onChange }) {
  return (
    <label className="search">
      <span className="visually-hidden">Search IPOs</span>
      <input
        type="search"
        placeholder="Search company, brand or symbol…"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  )
}
