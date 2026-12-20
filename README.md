# Indian IPO Tracker

A free, personal-use dashboard for Indian Mainboard and SME IPOs. See [plan.md](plan.md) for the full plan.

> **Disclaimer:** This is a personal research tool, not investment advice. Grey Market Premium (GMP) is unofficial and speculative.

## How it works

A scheduled GitHub Actions workflow (~08:00 and ~19:00 IST) runs the Python collector, which fetches IPO data and GMP data, validates them, and writes `data/ipos.json` plus dated history. The workflow commits the data, builds the React app, and deploys it to GitHub Pages. If a source fails or returns suspicious data, the previous valid data is kept and the failure is shown on the dashboard.

| Path | Purpose |
|---|---|
| `backend/app/collector.py` | Entry point: fetch → validate → normalize → match GMP → write snapshot + history |
| `backend/app/sources/` | One adapter per data source (replaceable) |
| `backend/app/main.py` | Optional local FastAPI for debugging |
| `frontend/` | React + Vite dashboard (reads `data/ipos.json`) |
| `data/ipos.json` | Latest validated snapshot |
| `data/history/`, `data/gmp_history.ndjson` | Committed history |
| `.github/workflows/` | `refresh-and-deploy.yml` (scheduled), `ci.yml` (PRs) |

### Data sources

- IPO data: [rahulgokhale.in](https://rahulgokhale.in/api/) — free with attribution; facts as published by SEBI/NSE/BSE.
- GMP: [gmptoday.in](https://gmptoday.in/api/) — CC BY 4.0. **The public API currently returns a sample of ~3 IPOs**, so most IPOs show GMP as N/A.

## Local setup

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

pytest                                   # run tests
python -m app.collector                  # fetch live data into ../data/
python -m scripts.rebuild_db             # rebuild local SQLite from history
uvicorn app.main:app --reload            # optional local API at http://127.0.0.1:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev                              # http://localhost:5173 (serves ../data/ipos.json)
npm test                                 # status-derivation tests
npm run build                            # production build in dist/
```

To read from the local FastAPI instead of the static file: `VITE_API_URL=http://127.0.0.1:8000 npm run dev`.

## Deploying to GitHub Pages

1. Create a GitHub repository and push this project to `main`.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. **Settings → Actions → General → Workflow permissions: Read and write.**
4. Run **Actions → Refresh data and deploy → Run workflow** once to publish.

After that it refreshes and redeploys automatically twice a day. Note: on the free plan the repository and site are public.
