# Indian IPO Tracker — Project Objectives & Implementation Plan

**Project Name:** Indian IPO Tracker  
**Project Type:** Personal-use web application  
**Primary Market:** Indian Mainboard and SME IPOs  
**Backend:** Python FastAPI  
**Frontend:** React + Vite  
**Database:** Committed JSON history files (production) + SQLite (local analysis)  
**Hosting:** GitHub Pages (alternative: Cloudflare Pages + Cloudflare Access for private access)  
**Automation:** GitHub Actions (single collect → build → deploy workflow)  
**Budget:** ₹0 — No paid APIs, subscriptions, or hosting services

---

# 1. Project Objective

Build a completely free, reliable, and user-friendly Indian IPO tracking application that provides a centralized dashboard for monitoring upcoming, currently open, and recently closed IPOs.

The application should collect IPO information from publicly accessible data sources, normalize the information, maintain historical records, and display the latest available information through a responsive React dashboard.

The primary goal is to make IPO research easier by providing:

- Complete IPO information for Mainboard and SME categories.
- Upcoming, open, and closed IPO tracking.
- IPO opening and closing dates.
- Price bands, issue sizes, and lot sizes.
- Subscription information wherever available.
- Grey Market Premium (GMP) research data, where available and appropriate.
- Estimated listing-price calculations based on sourced data.
- Historical IPO data and changes.
- Daily automated data collection.
- A clean dashboard with search and filtering.

**Important:** This is a personal research application, not an investment advisory or trading platform. GMP is unofficial and speculative.

# 2. Core Requirements

## 2.1 Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Fetch Indian IPO information from free public sources | High |
| FR-02 | Track Mainboard IPOs | High |
| FR-03 | Track SME IPOs | High |
| FR-04 | Identify upcoming IPOs | High |
| FR-05 | Identify currently open IPOs | High |
| FR-06 | Track recently closed IPOs | High |
| FR-07 | Display price band and lot size | High |
| FR-08 | Display issue size and dates | High |
| FR-09 | Display subscription data where available | Medium |
| FR-10 | Integrate an unofficial GMP research feed where appropriate | Medium |
| FR-11 | Calculate estimated listing price from sourced GMP | Medium |
| FR-12 | Maintain historical data snapshots | High |
| FR-13 | Provide search and filtering | High |
| FR-14 | Automate data collection twice daily (morning and post-market) | High |
| FR-15 | Deploy dashboard on GitHub Pages | High |
| FR-16 | Display data source and last-updated timestamp | High |
| FR-17 | Preserve the last valid snapshot if a refresh fails or fails sanity checks | High |
| FR-18 | Compute IPO status in the browser from dates (IST) so it is never stale | High |
| FR-19 | Track and display per-source health (last success, last error) | Medium |
| FR-20 | Persist history in production via committed, dated JSON files | High |

## 2.2 Non-Functional Requirements

- No paid APIs or services.
- No paid hosting.
- Responsive desktop and mobile UI.
- Clean separation between frontend and backend.
- Reusable and maintainable code.
- Proper exception handling.
- Source attribution for collected information.
- No fabricated IPO or GMP values.
- Efficient API requests and reasonable caching.
- Historical data preservation.
- Easy local setup and deployment.

# 3. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | React.js | Dashboard UI |
| Build Tool | Vite | Frontend development and build |
| Styling | CSS | Responsive UI |
| Backend | Python FastAPI | REST APIs and data processing |
| HTTP Client | HTTPX | Fetch external data |
| Validation | Pydantic | Source response and snapshot validation |
| History Storage | Dated JSON / NDJSON files in Git | Production historical storage |
| Database | SQLite | Local analysis (rebuilt from JSON history) |
| Data Exchange | JSON | Frontend/backend communication |
| Testing | pytest | Backend tests using saved raw responses as fixtures |
| Automation | GitHub Actions | Scheduled data collection |
| Hosting | GitHub Pages | Free static dashboard hosting |
| Version Control | GitHub | Source code management |

## 3.1 Hosting Architecture

GitHub Pages supports static websites and cannot directly host a continuously running FastAPI backend.

Therefore, the application will use the following architecture:

**Production mode:**

1. A single GitHub Actions workflow runs on schedule (twice daily) or manually.
2. The collector fetches IPO data and GMP data from public sources independently.
3. Python validates (Pydantic schema + sanity checks) and normalizes the records.
4. If validation passes, the latest snapshot is written to `data/ipos.json` and a dated copy is appended to `data/history/`.
5. If validation fails, the previous snapshot is kept and the failure is recorded in `source_health`.
6. The workflow commits the updated data files.
7. **In the same workflow**, React is built and deployed to GitHub Pages.
8. React reads the JSON snapshot, computes status from dates in IST, and performs search and filtering client-side.

**Why a single workflow:** commits pushed by a workflow using the default `GITHUB_TOKEN` do **not** trigger other workflows. A separate `pages.yml` listening for `push` would never run after a data refresh, leaving the site stale.

**Why JSON history instead of SQLite in production:** GitHub Actions runners are ephemeral. A SQLite file created during a run is discarded unless committed, and committing a binary database bloats the repository. Dated JSON files are diff-friendly and are the production source of truth for history.

**Local development mode:**

1. FastAPI runs locally (optional, for debugging and analysis).
2. Python collector fetches source data.
3. SQLite is built from `data/history/` for ad-hoc queries.
4. React can consume either the static JSON (default, same as production) or the FastAPI endpoints.
5. The developer can test APIs and data processing locally.

Search, filtering, and status calculation live in React only, so production and local behaviour are identical and the logic is not duplicated in FastAPI.

This architecture avoids the need for a paid backend hosting service.

## 3.2 Hosting Options

GitHub Pages is the default. Alternatives, all with free tiers:

| Platform | Free Tier | Strengths | Limitations |
|---|---|---|---|
| GitHub Pages (default) | Free | Simplest; native Actions integration | Free plan requires a **public** repository; no access control |
| Cloudflare Pages | Unlimited bandwidth | Cloudflare Access can make the site private (free up to 50 users); Cron Triggers and D1 (SQLite-compatible) available later | Slightly more setup |
| Firebase Hosting | Spark plan (10 GB storage, ~360 MB/day transfer) | Firebase Auth, Firestore free tier, free FCM push notifications | Cloud Functions require the Blaze (pay-as-you-go) plan — avoid to stay at ₹0 |
| Netlify / Vercel | Generous hobby tiers | Preview deploys per branch; Vercel supports Python functions | Hobby tier is non-commercial only |

If a live backend is ever needed:

| Platform | Notes |
|---|---|
| Render (free) | Runs FastAPI; sleeps after ~15 min idle; disk is ephemeral, so pair with an external DB |
| Hugging Face Spaces (Docker) | Free FastAPI hosting; sleeps when idle |
| Oracle Cloud Always Free VM | Always-on VM for FastAPI + SQLite + cron; requires card verification and self-maintenance |
| Turso / Cloudflare D1 / Supabase | Free hosted databases; Turso and D1 are SQLite-compatible |

**Decision:** GitHub Pages + Actions for v1. Move to Cloudflare Pages + Access if the dashboard must be private.

# 4. External Data Sources

The application should prioritize free and publicly accessible sources.

## 4.1 IPO Information API

Candidate source:

`https://rahulgokhale.in/api/v1/ipos/latest.json`

Purpose:

- Retrieve IPO records.
- Retrieve issue dates.
- Retrieve price bands.
- Retrieve issue details.
- Retrieve offer document references where available.

The collector must inspect the actual response structure before implementing field mappings.

This is a third-party public feed, not an official NSE or BSE API.

For verification, use primary information from:

- NSE official website.
- BSE official website.
- SEBI public issue filings.
- Official IPO offer documents.

Both candidate sources are small third-party feeds that may change format or disappear without notice. Each source must be implemented behind a common adapter interface (e.g. `fetch() -> list[RawRecord]`, `normalize(raw) -> list[Ipo]`) so it can be replaced without touching the rest of the pipeline.

## 4.2 GMP Data Source

Candidate source:

`https://gmptoday.in/api/gmp.json`

GitHub repository:

`https://github.com/Spectrumz00/india-ipo-gmp-data`

Purpose:

- Retrieve available GMP information.
- Track sourced GMP changes.
- Maintain a separate GMP history.
- Calculate indicative listing prices when valid input values exist.

GMP rules:

1. Never generate fake GMP values.
2. Never assume missing GMP is zero.
3. Display `N/A` when information is unavailable.
4. Store the GMP source separately.
5. Store the collection timestamp.
6. Avoid matching different IPOs based on ambiguous company names.
7. Label GMP as unofficial and speculative.
8. Check applicable SEBI guidance before publishing or redistributing GMP information. Note that a GitHub Pages site on the free plan is public.

GMP matching rule (in order):

1. Match on exchange symbol when both records have one.
2. Otherwise, match on a normalized name (lowercase; strip "Ltd", "Limited", "IPO", punctuation, extra whitespace) **and** require overlapping open/close date windows.
3. If more than one candidate matches, or none, do not match. Leave GMP as `N/A` and log the unmatched record.

# 5. Application Modules

## Module 1: IPO Data Collector

**Technology:** Python + HTTPX

Responsibilities:

- Fetch IPO data.
- Fetch GMP data independently.
- Validate source responses against Pydantic models.
- Normalize data.
- Handle duplicate records.
- Handle unavailable sources.
- Run sanity checks before accepting a snapshot.
- Save raw responses for debugging.
- Generate JSON snapshots.
- Append dated historical snapshots.
- Record per-source health.

Sanity checks (reject the new snapshot and keep the previous one if any fail):

- Response parses and matches the expected schema.
- Record count has not dropped by more than 50% compared with the previous snapshot.
- Required fields (`name`, `open_date` or `close_date`) are present for the large majority of records.
- Dates parse correctly and `close_date >= open_date`.

Expected file:

`backend/app/collector.py`

## Module 2: Data Normalization

**Technology:** Python

Convert different external source formats into one consistent internal structure.

Expected file:

`backend/app/normalizer.py`

Normalized snapshot envelope (`data/ipos.json`):

```json
{
  "schema_version": 1,
  "generated_at": "2026-12-21T08:00:00+05:30",
  "source_health": {
    "ipo_feed": { "last_success": "2026-12-21T08:00:00+05:30", "last_error": null },
    "gmp_feed": { "last_success": "2026-12-20T19:00:00+05:30", "last_error": "HTTP 503" }
  },
  "ipos": []
}
```

Normalized IPO object:

```json
{
  "id": "unique-ipo-id",
  "name": "Company Name",
  "symbol": "COMPANY",
  "exchange": "NSE",
  "category": "Mainboard",
  "open_date": "2026-12-25",
  "close_date": "2026-12-29",
  "listing_date": null,
  "price_band": "100-110",
  "lot_size": 120,
  "issue_size": "500 Cr",
  "subscription": null,
  "gmp": null,
  "gmp_percent": null,
  "gmp_updated_at": null,
  "source_url": null,
  "source": "IPO public data feed",
  "gmp_source": null
}
```

The above is a schema example only, not a real IPO record.

Notes:

- All timestamps use ISO 8601 with the IST offset (`+05:30`). Dates are plain `YYYY-MM-DD` and interpreted in IST.
- `status` is **not stored**. The frontend derives it (Upcoming / Open / Closed / Listed) from the dates and the current IST time, so it is never stale between refreshes.
- `schema_version` is bumped whenever the structure changes, so the frontend can detect incompatible data.

The application should support missing fields without failing.

## Module 3: Historical Storage

**Technology:** Committed JSON / NDJSON files (production), SQLite (local)

Purpose:

- Store historical snapshots.
- Maintain collection timestamps.
- Support historical comparison.
- Allow local analysis without an external database.

Production history (committed to Git by the workflow):

| File | Content |
|---|---|
| `data/history/YYYY-MM-DD-HHMM.json` | Full validated snapshot for each successful run |
| `data/gmp_history.ndjson` | One appended line per IPO per run: `ipo_id`, `gmp_value`, `gmp_percentage`, `source`, `collected_at` |

To control repository size, history snapshots older than a chosen period (e.g. 12 months) may later be compacted into monthly archives.

Local SQLite (`data/ipo_tracker.db`, git-ignored) is rebuilt from these files by a script and used for ad-hoc queries and the optional FastAPI history endpoints.

Initial database tables:

### Table: ipo_snapshots

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key |
| collected_at | TEXT | Collection timestamp |
| payload_json | TEXT | Complete snapshot |

### Future Table: ipo_master

| Column | Type |
|---|---|
| id | INTEGER |
| ipo_name | TEXT |
| symbol | TEXT |
| category | TEXT |
| exchange | TEXT |
| open_date | TEXT |
| close_date | TEXT |
| price_band | TEXT |
| lot_size | INTEGER |
| issue_size | TEXT |

### Future Table: gmp_history

| Column | Type |
|---|---|
| id | INTEGER |
| ipo_id | TEXT |
| gmp_value | REAL |
| gmp_percentage | REAL |
| source | TEXT |
| collected_at | TEXT |

Historical records should not be overwritten during refreshes.

## Module 4: FastAPI Backend (Local Only, Optional)

The FastAPI backend is a local development and analysis tool. It is not deployed and is not required for the production dashboard. Production filtering and search happen in React.

Expected file:

`backend/app/main.py`

Initial API endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | API health check |
| GET | `/api/ipos` | Retrieve IPO records |
| GET | `/api/ipos?status=Open` | Filter by status |
| GET | `/api/ipos?category=SME` | Filter by category |
| GET | `/api/ipos?q=company` | Search IPOs |
| GET | `/api/history` | Retrieve historical snapshots |

Future endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/ipos/{id}` | Individual IPO details |
| GET | `/api/ipos/{id}/history` | Historical IPO information |
| GET | `/api/ipos/{id}/gmp-history` | GMP history |
| GET | `/api/statistics` | Dashboard statistics |

Do not expose an unauthenticated public refresh endpoint. For personal use, trigger collection through the command line or GitHub Actions.

## Module 5: React Dashboard

**Technology:** React + Vite

Expected file:

`frontend/src/App.jsx`

### Dashboard sections

**A. Header**

- Application name.
- Last refresh timestamp.
- Refresh button for local API mode.

**B. Summary Cards**

- Total IPOs.
- Open IPOs.
- Upcoming IPOs.
- Recently closed IPOs.

**C. IPO Categories**

- All.
- Mainboard.
- SME.

**D. Status Filters**

- All.
- Upcoming.
- Open.
- Closed.
- Listed.

**E. IPO Table**

| Company | Category | Status | Open Date | Close Date | Price Band | Lot Size | GMP |
|---|---|---|---|---|---|---|---|

**F. Search**

Search by:

- Company name.
- IPO name.
- Symbol.

**G. Data Information**

- Last updated.
- Data source.
- Data freshness.
- Source health (last success / last error per feed).
- GMP disclaimer.

### Client-side logic

- Status (Upcoming / Open / Closed / Listed) is computed from dates using the current IST time.
- Search and filtering run over the loaded JSON in the browser.
- If `schema_version` is unsupported, show a clear error instead of rendering wrong data.

## Module 6: IPO Detail View

Future enhancement.

When a user selects an IPO, show:

- Company name.
- IPO category.
- Exchange.
- Issue dates.
- Price band.
- Lot size.
- Issue size.
- Subscription details.
- Listing date.
- Offer document links.
- GMP information, if available.
- Historical changes.

## Module 7: GMP Calculator

Calculate an indicative listing price using sourced information.

Formula:

```text
Estimated Listing Price = Issue Price + GMP

GMP Percentage =
(GMP / Issue Price) × 100
```

Example using illustrative values:

```text
Issue Price = ₹100
GMP = ₹25

Estimated Listing Price = ₹125

GMP Percentage = 25%
```

This is only an arithmetic illustration. It is not a listing-price prediction.

The calculator should:

- Use the upper issue price when calculating from a price band, if that is the chosen and clearly displayed convention.
- Display the exact issue price used.
- Display the GMP source and timestamp.
- Avoid calculations if GMP or issue price is unavailable.
- Clearly label the output as indicative.

# 6. Project Folder Structure

```text
indian-ipo-tracker/
│
├── .github/
│   └── workflows/
│       ├── refresh-and-deploy.yml   # collect → validate → commit → build → deploy
│       └── ci.yml                   # pytest + frontend build on pull requests
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── collector.py
│   │   ├── normalizer.py
│   │   ├── validation.py
│   │   ├── matching.py
│   │   ├── history.py               # dated snapshots + GMP history files
│   │   ├── db.py
│   │   ├── models.py
│   │   ├── sources/
│   │   │   ├── base.py
│   │   │   ├── ipo_feed.py
│   │   │   └── gmp_feed.py
│   │   └── services/
│   │       ├── ipo_service.py
│   │       └── gmp_service.py
│   │
│   ├── scripts/
│   │   └── rebuild_db.py            # rebuild local SQLite from data/history
│   ├── tests/
│   │   ├── fixtures/                # saved raw source responses
│   │   ├── test_normalizer.py
│   │   ├── test_validation.py
│   │   ├── test_matching.py
│   │   ├── test_gmp.py
│   │   ├── test_collector.py
│   │   ├── test_db.py
│   │   └── test_api.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── SummaryCards.jsx
│   │   │   ├── IpoTable.jsx
│   │   │   ├── GmpCell.jsx
│   │   │   ├── StatusBadge.jsx
│   │   │   ├── SearchBar.jsx
│   │   │   ├── FilterTabs.jsx       # category + status segmented controls
│   │   │   ├── DataInfo.jsx         # source health + attribution
│   │   │   └── Disclaimer.jsx
│   │   │
│   │   ├── pages/
│   │   │   └── Dashboard.jsx        # IpoDetails.jsx deferred to Module 6
│   │   │
│   │   ├── services/
│   │   │   └── ipoApi.js
│   │   │
│   │   ├── utils/
│   │   │   ├── status.js            # derive status from dates in IST
│   │   │   ├── status.test.js       # node --test
│   │   │   └── format.js
│   │   │
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   │
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── data/
│   ├── ipos.json                    # latest validated snapshot
│   ├── history/                     # dated snapshots (committed)
│   ├── gmp_history.ndjson           # appended GMP history (committed)
│   ├── raw/                         # raw responses (git-ignored or short retention)
│   └── ipo_tracker.db               # local only (git-ignored)
│
├── .gitignore
├── README.md
└── plan.md
```

# 7. Implementation Roadmap

Development should happen phase by phase. Each phase must be tested before proceeding.

## Phase 1 — Project Setup

Tasks:

- Create repository.
- Create backend and frontend folders.
- Initialize Python virtual environment.
- Install FastAPI and HTTPX.
- Initialize React with Vite.
- Configure Git.
- Add `.gitignore`.
- Create initial README.

Deliverable:

A clean project that runs locally.

## Phase 2 — IPO Data Integration

Tasks:

- Inspect IPO source response.
- Save sample raw responses as test fixtures.
- Implement the source adapter interface.
- Implement HTTP request handling.
- Implement JSON parsing and Pydantic validation.
- Normalize source fields.
- Handle missing fields.
- Handle duplicate records.
- Implement sanity checks.
- Store raw responses.
- Generate `data/ipos.json` with `schema_version` and `source_health`.

Deliverable:

A working IPO data collector.

## Phase 3 — GMP Integration

Tasks:

- Inspect GMP source response.
- Implement GMP fetching separately.
- Normalize GMP data.
- Implement the symbol → normalized-name + date-window matching rule.
- Log unmatched GMP records.
- Store GMP source and timestamps.
- Handle unavailable GMP values.
- Add calculations where valid.

Deliverable:

A separate GMP research module.

## Phase 4 — Historical Storage

Tasks:

- Write dated snapshots to `data/history/`.
- Append GMP entries to `data/gmp_history.ndjson`.
- Implement `rebuild_db.py` to build local SQLite from history files.
- Retrieve historical records locally.
- Prevent failed or rejected refreshes from replacing valid data.

Deliverable:

Historical data storage that persists in production.

## Phase 5 — FastAPI Development (Local, Optional)

Tasks:

- Implement health endpoint.
- Implement IPO endpoint.
- Implement history endpoint.
- Configure local CORS.
- Test using Swagger UI.

Deliverable:

Working local FastAPI backend for debugging and analysis.

## Phase 6 — React Dashboard

Tasks:

- Design dashboard.
- Implement client-side status derivation (IST).
- Implement summary cards.
- Implement IPO table.
- Implement client-side search.
- Implement status filters.
- Implement category filters.
- Display GMP separately.
- Display source health and data freshness.
- Add loading and error states.
- Add responsive mobile layout.

Deliverable:

Functional React dashboard.

## Phase 7 — Automated Refresh and Deployment

Tasks:

- Create a single workflow `refresh-and-deploy.yml` that:
  1. Runs the Python collector.
  2. Validates the snapshot.
  3. Commits updated data files (only if changed).
  4. Builds the React production bundle.
  5. Uploads the GitHub Pages artifact and deploys.
- Schedule twice-daily collection.
- Add manual execution (`workflow_dispatch`).
- Preserve old valid data on failures.
- Configure the Vite base path.
- Configure repository Pages settings (source: GitHub Actions).
- Verify JSON data loading on the live site.

Schedule (cron is in UTC):

| Run | IST | Cron |
|---|---|---|
| Morning | ~08:00 | `30 2 * * *` |
| Post-market | ~19:00 (after final-day subscription figures settle) | `30 13 * * *` |

Scheduled runs may be delayed by several minutes during high load. In public repositories, scheduled workflows can be automatically disabled after 60 days without repository activity — check the Actions tab periodically.

Deliverable:

Automated refresh and live static dashboard on GitHub Pages.

## Phase 8 — Testing and Validation

Tasks:

- Test source availability.
- Test invalid JSON.
- Test schema changes and sanity-check rejection.
- Test missing fields.
- Test missing GMP.
- Test duplicate IPOs.
- Test GMP matching (ambiguous and unmatched cases).
- Test status derivation around IST date boundaries.
- Test search.
- Test filters.
- Test historical snapshots.
- Test mobile responsiveness.
- Test the refresh-and-deploy workflow.

Deliverable:

Stable first release.

# 8. Automated Refresh Workflow

The collection and deployment process (single workflow, twice daily) should work as follows:

```text
GitHub Actions Trigger (schedule or manual)
        |
        v
Initialize Python Environment
        |
        v
Install Dependencies
        |
        v
Fetch IPO Data
        |
        v
Validate IPO Response (schema + sanity checks)
        |
        v
Fetch GMP Data Separately
        |
        v
Normalize IPO Records
        |
        v
Match Available GMP Records
        |
        v
Generate JSON Snapshot + Update source_health
        |
        v
Validate Snapshot
        |
        v
Write ipos.json, Append History Files
        |
        v
Commit Updated Data (if changed)
        |
        v
Build React Bundle
        |
        v
Deploy to GitHub Pages
```

Important:

- If the IPO source fails or fails sanity checks, retain the previous valid snapshot and still record the error in `source_health`.
- If GMP source fails, update IPO information without replacing valid GMP data with fabricated values.
- Log errors.
- Record the timestamp of the last successful collection per source.
- Avoid unnecessary repeated requests.
- Always run the build and deploy steps in the same workflow; a separate push-triggered Pages workflow will not fire on commits made with `GITHUB_TOKEN`.

# 9. Dashboard Design Guidelines

The dashboard should use a clean financial-market style.

Suggested design:

- Dark navy background.
- Green accent color.
- Clean typography.
- Compact information cards.
- Responsive IPO table.
- Clear status indicators.
- Minimal visual clutter.
- Readable dates and price values.

The interface should prioritize information clarity over unnecessary animations.

# 10. Cost and Resource Plan

| Resource | Selected Service | Cost |
|---|---|---|
| Frontend | React + Vite | Free |
| Backend | FastAPI | Free |
| Database | SQLite (local) + JSON history in Git | Free |
| IPO Data | Public JSON feed | Free |
| GMP Data | Public/community feed | Free |
| Hosting | GitHub Pages (or Cloudflare Pages) | Free |
| Automation | GitHub Actions | Free within usage limits |
| Version Control | GitHub | Free |

No paid services should be introduced without explicit approval.

# 11. Security and Data Integrity

- No brokerage or bank credentials.
- No UPI credentials.
- No personal financial account integration.
- No hardcoded API keys.
- No unauthenticated public refresh endpoint.
- Validate external JSON data.
- Keep source attribution.
- Preserve collection timestamps.
- Do not treat unofficial GMP as official market data.
- Do not fabricate missing values.
- Avoid committing unnecessary local database files.
- Be aware that a free-plan GitHub Pages site and its repository are public. Use Cloudflare Pages + Cloudflare Access if the dashboard must be private.
- Use the minimum workflow permissions required (`contents: write`, `pages: write`, `id-token: write`).

# 12. Testing Checklist

## Backend

- [ ] FastAPI starts successfully (local).
- [ ] Health endpoint works.
- [ ] IPO source fetch works.
- [ ] GMP source fetch works independently.
- [ ] JSON normalization works.
- [ ] Invalid records are handled.
- [ ] Duplicate records are handled.
- [ ] Sanity checks reject bad snapshots and keep the previous one.
- [ ] GMP matching handles ambiguous and unmatched cases.
- [ ] Snapshot generation works.
- [ ] History files are written and appended correctly.
- [ ] Local SQLite rebuilds from history files.
- [ ] History endpoint works.
- [ ] `pytest` passes in CI.

## Frontend

- [ ] Dashboard loads.
- [ ] IPO data displays correctly.
- [ ] Status is derived correctly from dates in IST.
- [ ] Summary counts are accurate.
- [ ] Search works.
- [ ] Status filters work.
- [ ] Category filters work.
- [ ] GMP is displayed separately.
- [ ] Missing values show N/A.
- [ ] Last-updated timestamp displays.
- [ ] Source health displays.
- [ ] Error and empty states work.
- [ ] Mobile layout works.

## Deployment

- [ ] Refresh-and-deploy workflow succeeds end to end.
- [ ] Both scheduled runs are configured.
- [ ] Data commit is skipped when nothing changed.
- [ ] Pages deployment runs after every data refresh.
- [ ] Static JSON loads correctly.
- [ ] Repository base path is configured correctly.

# 13. Future Enhancements

After the first stable release, consider (roughly in priority order):

**High value, low effort**

1. Telegram bot alerts via GitHub Actions (IPO opens today, closes tomorrow, allotment today, large GMP change).
2. Calendar feed (`ipos.ics`) generated at build time, subscribable from Google Calendar.
3. Allotment, refund, and listing dates, plus links to registrar allotment-status pages (KFintech, MUFG Intime, Bigshare).
4. Category-wise subscription (QIB / NII / Retail / Employee).
5. Installable PWA with offline access to the last snapshot.

**Research features**

6. GMP vs. actual listing price comparison using official NSE/BSE listing prices.
7. GMP history sparklines per IPO, from `gmp_history.ndjson`.
8. Anchor investor details and lock-in end dates.
9. IPO calendar view.
10. IPO detail pages.
11. Historical subscription trends.
12. Watchlist and personal notes (stored in browser `localStorage`).
13. CSV export.
14. Advanced filters and IPO comparison.
15. Historical market statistics.

**Engineering**

16. TypeScript types or JSON Schema generated from the Pydantic models to keep frontend and backend in sync.
17. History compaction to control repository size.

These features should not delay the first working version.

# 14. Definition of Done

The first version will be considered complete when:

- [ ] Complete project structure is created.
- [ ] FastAPI backend runs locally.
- [ ] IPO data collector fetches real source data.
- [ ] Data is validated and normalized into a consistent structure.
- [ ] GMP is integrated separately where available.
- [ ] Historical snapshots persist in production via committed JSON files.
- [ ] React dashboard displays IPO information with client-derived status.
- [ ] Search and filters work.
- [ ] Missing values are handled correctly.
- [ ] Twice-daily refresh-and-deploy automation is configured.
- [ ] GitHub Pages deployment works after every refresh.
- [ ] No paid APIs or services are used.
- [ ] No fake IPO or GMP information is displayed.

---

# 15. Development Principles

1. Build a working feature before adding the next feature.
2. Keep frontend, backend, and data collection responsibilities separate.
3. Use real source data instead of hardcoded sample records.
4. Keep external source integrations replaceable.
5. Preserve historical information.
6. Handle failures gracefully.
7. Prefer official sources for important IPO facts.
8. Keep GMP clearly identified as unofficial.
9. Keep the application completely free.
10. Prioritize correctness, reliability, and maintainability.

**Final objective:** Create a dependable, zero-cost Indian IPO research dashboard that automatically tracks IPO information, preserves historical snapshots, and provides a simple interface for monitoring the Indian IPO market.