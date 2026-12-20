const SUPPORTED_SCHEMA_VERSION = 1

/**
 * Load the IPO snapshot.
 *
 * Default: the static data/ipos.json (same file in dev and on GitHub Pages).
 * Set VITE_API_URL (e.g. http://127.0.0.1:8000) to read from the local FastAPI instead;
 * it returns the identical structure.
 */
export async function fetchSnapshot() {
  const api = import.meta.env.VITE_API_URL
  const url = api ? `${api.replace(/\/$/, '')}/api/ipos` : `${import.meta.env.BASE_URL}data/ipos.json`

  const response = await fetch(url, { cache: 'no-cache' })
  if (!response.ok) {
    throw new Error(`Could not load IPO data (HTTP ${response.status}).`)
  }
  const data = await response.json()
  if (data.schema_version !== SUPPORTED_SCHEMA_VERSION) {
    throw new Error(
      `Unsupported data format (schema_version ${data.schema_version}, expected ${SUPPORTED_SCHEMA_VERSION}).`,
    )
  }
  return data
}
