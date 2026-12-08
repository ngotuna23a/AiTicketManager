# Desk — AI Ticket Management

A local, single-user portfolio MVP with three modules: Ticket Management, AI Classification and Dashboard. React + TypeScript + Vite, FastAPI, SQLAlchemy and SQLite. No authentication or production hosting is included.

![Dashboard with synthetic support requests](docs/screenshots/portfolio-dashboard.png)

**v1.0.0 release scope — Offline MVP (Owner approved).** Offline external review PASS at `735e3cf`; Owner accepts the one-request Gemini E2E FAIL (HTTP504). No further v1 Gemini investigation or retry is planned. Live authentication/output/persistence/edit remain NOT VERIFIED. See the [Gemini E2E report](docs/GEMINI_E2E_REPORT.md), [release packet](docs/V1_FINAL_RELEASE_PACKET.md) and [v1.0.0 release](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v1.0.0). Release publication is gated on passing offline checks. v2 remains design-only at V2.0 Implementation Approval Gate.

[![CI](https://github.com/ngotuna23a/AiTicketManager/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ngotuna23a/AiTicketManager/actions/workflows/ci.yml)

## Features

- Ticket CRUD, literal search, category/status/priority filters, stable sorting and server-side pagination.
- Dashboard counts, resolution rate, high-priority insight and accessible status-distribution bars, derived from SQLite data.
- Explicit classification with Category, Priority and Summary; human review/editing; independent Mock and Gemini adapters. Mock uses deterministic English/Vietnamese rules with LOW/MEDIUM/HIGH, bounded negation/context handling and an extractive preview; it is not an LLM.
- Strict input/output validation, safe errors, bounded timeout/retry and stale-classification protection.
- Loading/empty/error states, success toasts, responsive layout, labelled controls and delete confirmation.
- Exact signed-64 ID handling across frontend routes and mutations. New databases prevent deleted Ticket ID reuse; existing databases require a separately approved migration.

## Clean-clone Quickstart (offline Mock)

Prerequisites: Python 3.13, Node 24+ with npm, Git, network for dependency installation. Locally verified on Windows with Python 3.13.9, Node 26.14.0 and npm 11.21.3. CI targets Python 3.13 and Node 24 on Ubuntu; inspect the actual Actions run before claiming a hosted PASS.

PowerShell, from your chosen parent directory:

```powershell
git clone --branch v1.0.0 --single-branch https://github.com/ngotuna23a/AiTicketManager.git
Set-Location AiTicketManager
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location frontend
npm ci
Set-Location ..
```

Use the immutable release tag above after publication; inspect its exact SHA and hosted CI in the release notes. For the running app alone, `backend/requirements.lock.txt` installs runtime and existing tests; `requirements-dev.txt` also pins coverage and Ruff. No global upgrade or API Key is required.

Optional demo seed, from repo root:

```powershell
.\.venv\Scripts\python.exe scripts/seed_demo.py --database backend/portfolio-demo.db
```

This creates 24 synthetic English/Vietnamese Tickets with manually assigned labels/statuses. It refuses existing files and SQLite companion files; rerunning cannot overwrite or reset data. Choose another NEW filename if it already exists. No AI calls occur. The seeded DB is Git-ignored and is not part of a clean clone.

Terminal 1, backend:

```powershell
Set-Location backend
$env:AI_MODE = 'mock'
$env:DATABASE_URL = 'sqlite:///./portfolio-demo.db'
$env:FRONTEND_ORIGIN = 'http://127.0.0.1:5173'
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Without the optional seed, startup creates an empty database and four fixed categories. The commands do not load `.env`. Persist Tickets by keeping the same DB path and backend working directory on restart; browser reload does not erase SQLite records. Never delete an Owner database to reset the demo.

Terminal 2, from repo root:

```powershell
Set-Location frontend
npm run dev
```

Open [app](http://127.0.0.1:5173), [Swagger](http://127.0.0.1:8000/docs) and [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Use `127.0.0.1` consistently for CORS. If ports are occupied, leave existing servers alone: choose a separate DB and free ports, update FRONTEND_ORIGIN and VITE_API_BASE_URL. For example use backend 8003 and frontend 5176; for a second Vite instance in the same checkout, its CLI supports `npm run dev -- --port 5176 --strictPort --bypass-lock`.

## Architecture and design

```mermaid
flowchart LR
  UI[React SPA] --> HTTP[FastAPI controllers]
  HTTP --> S[TicketService / DashboardService]
  S --> R[TicketRepository]
  R --> DB[(SQLAlchemy / SQLite)]
  S --> AI[AIClassifier]
  AI --> Mock[MockClassifier]
  AI --> Gemini[Optional Gemini Developer API]
```

The backend keeps presentation, business logic and data access separate. Provider adapters never access the DB. Classification validates an immutable snapshot and commits with an updated_at guard; no DB transaction spans a provider call. Frontend pages/components/hooks/services/types remain within the existing structure. No new module, layer or stack.

[INVEST requirements](docs/requirements.md) · [IA and UX](docs/uiux.md) · [C4 and structure](docs/architecture.md) · [ERD](docs/erd.md) · [Class diagram](docs/class-diagram.md) · [Sequence diagrams](docs/sequence-diagrams.md) · [OpenAPI 3.0.3](docs/openapi.yaml).

Seven operations: POST/GET `/tickets`, GET/PATCH/DELETE `/tickets/{id}`, POST `/tickets/{id}/classify`, GET `/dashboard/stats`. Canonical OpenAPI is validated against runtime routes and responses. List pagination preserves `Ticket[]` plus X-Total-Count/X-Page/X-Page-Size headers. All valid status transitions, including resolve/reopen, remain supported.

HTTP Ticket IDs remain positive signed-64 JSON **numbers**. React preserves decimal tokens as strings using JSON.parse source context; older browsers support safe integers and reject unsafe IDs without rounding. Use a current browser. New DBs use AUTOINCREMENT. **Existing DBs retain ID reuse until separately migrated**, see [ID decision and migration proposal](docs/ID_MIGRATION_DECISION.md).

## Three-minute demo

1. Start Mock with the optional synthetic seed; inspect KPI totals and status distribution.
2. Search/filter/sort Tickets and change pages. Create `Urgent invoice question` / `Synthetic demo: payment appears blocked.`
3. Open it, click Classify and inspect Mock/Demo, BILLING/HIGH and summary. Edit priority/category to demonstrate human review.
4. Change description/status; stale summary/source/time clear. Revisit Dashboard to see updated counts.
5. Try Delete cancellation, then confirmation; inspect success toast and refreshed list.

[Screenshots](docs/screenshots) show actual local UI with synthetic data. They do not prove Live classification or deployment.

## AI evidence and safe configuration

| Mode/check | Evidence |
|---|---|
| Mock workflows | Local API/UI tests PASS, no key/network required by app |
| Mock quality (remediation evidence) | Frozen baseline24: Category/Priority/Joint24/24; independent holdout final16/24,14/24,10/24. Before and first-after preserved; bounded rules still miss14 holdout cases |
| Historical limited Gemini | One Owner-authorized synthetic adapter result PASS after a provider-schema fix |
| Latest Gemini Live E2E attempt | FAIL: one UI-initiated request returned upstream HTTP504; no retry. Authentication/structured output/persistence/human edit NOT VERIFIED |
| Gemini quality evaluation | NOT VERIFIED; no accuracy claim from the one failed synthetic E2E attempt |

Read the [final AI quality report](docs/FINAL_AI_QUALITY_REPORT.md), [evaluation and gated E2E procedure](docs/AI_EVALUATION_REPORT.md), and [private Gemini setup](docs/GEMINI_LIVE_SETUP.md). Configure the key only in your backend process or a private Git-ignored `backend/.env` that **you** edit. If creating that file, copy `.env.example` only when absent; never overwrite an existing file. Uvicorn can load it with `--env-file .env`, but Mock Quickstart deliberately does not. Never send keys in chat, commit them, put them in VITE_* variables or show them in logs/screenshots.

Gemini sends Ticket title/description to Google's external API only on explicit classification. Use synthetic data, review provider privacy/quota terms and obtain separate Owner approval before any call. Structured validation limits shape, not semantic correctness or prompt-injection resistance. No silent fallback.

## Tests, lint and evaluation

From repo root (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m ruff check .
Set-Location backend
..\.venv\Scripts\python.exe -m coverage run --rcfile=../pyproject.toml -m pytest -q
..\.venv\Scripts\python.exe -m coverage report --rcfile=../pyproject.toml --fail-under=80
Set-Location ../frontend
npm test
npm run typecheck
npm run build
Set-Location ..
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider mock
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider mock --dataset evaluation/holdout_tickets.json --output artifacts/ai-evaluation-mock-holdout.json
.\.venv\Scripts\python.exe scripts/scan_secrets.py --history
.\.venv\Scripts\python.exe scripts/audit_dependencies.py --output artifacts/portfolio-dependency-audit.json
```

Recorded local verification:119 backend and5 frontend tests PASS; lint/TypeScript/build and32 browser groups PASS; combined app coverage95.83% (statements96.53%, branches90.79%). All84 prior cases, including69 original regressions, remain. RV-08 intentionally replaces the test that required incorrect predictions. See [final evidence](docs/FINAL_AI_QUALITY_EVIDENCE.json) and [Test Report](docs/TEST_REPORT.md). Coverage excludes scripts/frontend; full frontend coverage is not claimed. [CI workflow](.github/workflows/ci.yml) uses pinned Actions, contents:read and no credentials/Live calls; verify the actual hosted run for the exact published tip separately.

Evaluation defaults to a provider-specific report (`ai-evaluation-mock.json` or `ai-evaluation-gemini.json`) inside artifacts/. Use explicit distinct outputs to compare same-provider datasets. Gemini evaluation still requires separate Owner approval, `--allow-live`, an explicit `--limit` and private process configuration; no Gemini quality evaluation was run. The separately approved one-request E2E budget is now spent; no further Live call is authorized. Perfect baseline labels do not establish general accuracy: first-after holdout was15/24 category,14/24 priority,10/24 joint; final16/24 category is post-review diagnostic rescoring.

Browser scripts require a NEW, EMPTY, isolated Mock DB, Chrome on Windows and explicit `SMOKE_API_URL`/`SMOKE_FRONTEND_URL`; instructions/evidence are in the report. They must never target the Owner demo DB. Reports/runtime artifacts/DBs remain ignored. Pattern-based secret scanning is not proof that all secrets are absent. No auth, production/security certification, exhaustive accessibility audit or load-testing claim.

## Portfolio bullets

- Built a React/TypeScript support workspace and FastAPI three-tier backend with validated OpenAPI 3.0.3, SQLite persistence and searchable, paginated Ticket workflows.
- Implemented human-reviewed classification through independent Mock/Gemini adapters with structured validation, bounded retries/timeouts and stale-update guards.
- Preserved exact signed-64 identifiers across browser CRUD; added isolated regression, browser and bilingual synthetic evaluation evidence.
- Prepared least-privilege GitHub Actions CI, correctness lint and measured backend branch coverage; verify hosted run results separately. Full Gemini workflow remains unverified.

## License and delivery

[MIT License](LICENSE), selected by the Owner. Reviewed implementation is based on `735e3cf`, with accepted Mock/holdout limitations. Owner approved publication of the seven-path v1 documentation/evidence delta and release after offline CI and merged-source checks PASS. See [release packet](docs/V1_FINAL_RELEASE_PACKET.md), [E2E evidence](docs/GEMINI_E2E_EVIDENCE.json), [AI quality report](docs/FINAL_AI_QUALITY_REPORT.md) and [external findings](docs/EXTERNAL_REVIEW_FINDINGS.md). Gemini Live E2E remains FAIL HTTP504; no further Live request, database migration or history rewrite is authorized. Next gate: **V2.0 Implementation Approval Gate**. v2 is not implemented in this release.
