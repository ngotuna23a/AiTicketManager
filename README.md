# Desk — AI Ticket Management

A local full-stack portfolio project for Support Staff to record requests, track work and explicitly classify Tickets. Built through requirements, UX, architecture, implementation, tests and review. This is a single-user demo, not a production support platform.

![Enhanced dashboard captured from the running application with synthetic data](docs/screenshots/portfolio-dashboard.png)

## Features

- Create, read, update and delete Tickets; literal title/description search, status/priority/category filters, four stable sort orders and server-side pagination.
- Three React screens: dashboard, list with embedded Create form, detail with embedded Edit form.
- Dashboard counters read from SQLite through the API, with resolution rate, high-priority insight and accessible status-distribution bars.
- On-demand category, priority and summary classification; deterministic **Mock/Demo** by default.
- Optional Gemini adapter with structured output validation, finite timeout, sanitized errors and no silent fallback. One Owner-authorized synthetic live adapter check passed; live API persistence/UI and quota reliability remain unverified.
- Content edits clear stale summaries/AI metadata; atomic classification updates reject concurrent edits (409) and deleted records (404).
- Dismissible success toasts, retryable inline errors, cancelled stale reads, focus/Refresh data updates and a keyboard-focusable responsive table.

## Architecture and stack

```mermaid
flowchart LR
  UI[React + TypeScript + Vite] -->|HTTP JSON| HTTP[FastAPI routers]
  HTTP --> Services[TicketService / DashboardService]
  Services --> Repo[TicketRepository]
  Repo --> DB[(SQLite / SQLAlchemy)]
  Services --> AI[AIClassifier]
  AI --> Mock[MockClassifier]
  AI --> Gemini[Optional GeminiClassifier]
```

Python 3.13.9, Node 26.14.0 and npm 11.21.3 were used locally. Exact direct dependencies are in `backend/requirements.txt` and `frontend/package.json`; resolved versions are in `backend/requirements.lock.txt` and `frontend/package-lock.json`. No global runtime or package upgrade is required.

Backend separates HTTP, business logic and persistence. Two tables: `categories` and `tickets`. Foreign keys are enabled, categories seeded idempotently; no real customer data seeded. No router/UI library, authentication, RAG, agents, jobs, cloud deployment or Docker.

## Windows PowerShell setup

Run from `D:\AI-Ticket-Management` (or your checkout path). Dependency installation requires network and your environment's normal approval.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.lock.txt
Set-Location frontend
npm ci
Set-Location ..
```

The application reads process environment variables. For convenient local configuration, use `backend/.env` and start Uvicorn with `--env-file .env` as below; Uvicorn loads it before importing the app. Existing process variables take precedence. If the file is absent, copy `backend/.env.example` to `backend/.env` privately. The local file is Git-ignored; never commit it or send its contents through chat. Defaults remain mock.

Terminal 1 — backend:

```powershell
Set-Location D:\AI-Ticket-Management\backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --env-file .env --host 127.0.0.1 --port 8000 --no-access-log
```

Terminal 2 — frontend:

```powershell
Set-Location D:\AI-Ticket-Management\frontend
npm run dev
```

Open [the app](http://127.0.0.1:5173), [Swagger](http://127.0.0.1:8000/docs), or [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Use `127.0.0.1` consistently: the default CORS origin is exactly `http://127.0.0.1:5173`. Ports must be free; Vite uses strictPort.

Database defaults to `sqlite:///./tickets.db` relative to backend cwd. Schema and four fixed categories initialize on startup. No automatic destructive reset or migration. To select a separate demo DB, set `$env:DATABASE_URL = 'sqlite:///./demo-smoke.db'` before starting the backend.

The delivered24 preloaded demo Tickets are in `backend/demo-smoke.db`, and the current main app uses that file. Keep the same DATABASE_URL and backend working directory to retain them on restart; a different `.env` database URL opens a different database. Current enhancement demo runs in MOCK mode; no live request was made during this task.

## API contract

Canonical [OpenAPI 3.0.3 YAML](docs/openapi.yaml) is served at `/openapi.json`; `/docs` renders it. It is not a relabeled generated 3.1 schema. Tests validate the spec, check runtime drift and validate real response payloads. The `x-ai-mode` extension reports runtime provider mode for the UI; persisted `classification_source` identifies each saved result.

| Method | Endpoint | Behavior |
|---|---|---|
| POST | `/tickets` | title/description, 201 |
| GET | `/tickets?status=OPEN&priority=HIGH` | Legacy unpaginated Ticket array, filters optional |
| GET | `/tickets/{id}` | detail, 200/404 |
| PATCH | `/tickets/{id}` | allowed fields only, 200 |
| DELETE | `/tickets/{id}` | 204, no body |
| POST | `/tickets/{id}/classify` | validated, persisted classification |
| GET | `/dashboard/stats` | total/by_status/by_priority |

Errors share `{ "error": { "code": "...", "message": "..." } }`. Invalid inputs return 422; upstream/invalid output 502; unavailable configuration/provider 503; timeout 504; stale classification 409. User PATCH cannot write summary, IDs, timestamps or AI metadata. Only category accepts explicit null; omitted fields remain unchanged.

Optional list parameters: `q` (trimmed literal substring, max200/no NUL), `category`, `sort=newest|oldest|priority|updated`, `page` (1–1000000), `page_size` (1–100). Existing status/priority filters combine with AND. Supplying either pagination parameter enables paging with defaults1/10; body stays `Ticket[]` and `X-Total-Count`, `X-Page`, `X-Page-Size` headers carry metadata (CORS-exposed). Calls without paging stay unpaginated. Search escapes `%`/`_`; case behavior follows SQLite ASCII-oriented LIKE. UI defaults10 rows, preserves filters/sort in URL and resets page when applying controls. All valid status transitions remain allowed, including direct resolve/reopen.

## Offline demo (about 3 minutes)

1. View the empty dashboard, then open Tickets and Create ticket.
2. Use synthetic text: **Urgent invoice question** / **Demo only: invoice payment appears blocked.**
3. Search/filter/sort the list; use Previous/Next or change page size. Open detail and select Classify. Observe **Mock/Demo**, BILLING/HIGH and the saved summary, then review/edit category or priority.
4. Edit description/status. Old summary/source/time clear; category/priority remain adjustable.
5. Open dashboard to see actual counts, resolution rate and high-priority KPI. Return to detail and test Delete cancellation/confirmation and success toasts.

Mock uses simple deterministic keywords and is not evidence of real AI classification quality. After installation the mock app needs no internet or key. Swagger's default JS/CSS CDN does need network for its browser UI; the YAML/JSON contract remains local.

## Optional Gemini configuration

Detailed safe local setup: [Gemini Live Mode Owner guide](docs/GEMINI_LIVE_SETUP.md). Enter the key privately in Git-ignored `backend/.env` or use the masked PowerShell alternative; **never send a key through chat**. The limited synthetic adapter check passed; follow the guide to configure Gemini mode for Owner UI review. Further live calls require authorization.

Live API calls and transmitting Ticket text require separate Owner permission. Do not use real customer data in this demo. Original offline delivery made no live calls; a later Owner-requested key check passed through the live adapter with synthetic data after a provider-schema fix. See TEST_REPORT.md for its limits and an earlier transient503. Persistent Gemini mode still needs local configuration and backend restart.

After permission, configure process variables `AI_MODE=gemini`, `GEMINI_API_KEY` (through your secure local mechanism), `GEMINI_MODEL` (an account-accessible model you verify), and optionally `AI_TIMEOUT_SECONDS` (default 20, allowed >0 and <=120). Restart backend. No live model is assumed or hardcoded. Never commit/paste a key into source, docs, logs or screenshots.

`AI_MAX_ATTEMPTS` defaults1; opt into2 only if needed. The SDK retries transient transport failures (including timeout) and HTTP429/500/502/503/504 with short bounded backoff, never configuration/auth/input/local validation errors. Timeout applies per attempt, so2 attempts can use roughly twice the configured wait/quota. No automatic Gemini→Mock fallback: failure preserves saved data; retry explicitly or configure Mock/Demo. No Live API calls were made during the enhancement task.

Gemini mode displays an external-provider notice before classification; missing key/model returns 503 and never falls back to mock. Structured JSON is revalidated locally; no tools, SQL, status changes or external actions are granted to the model. Adapter automated tests use fake clients only.

## Validation

```powershell
# Backend (isolated temporary databases)
Set-Location D:\AI-Ticket-Management\backend
..\.venv\Scripts\python.exe -m pytest -q

# TypeScript and production build
Set-Location ..\frontend
npm run build

# Real UI smoke: Chrome must already be installed; run mock backend on an EMPTY
# separate demo-smoke.db and Vite on :5173 first. Never use an Owner database.
Set-Location ..
.\.venv\Scripts\python.exe scripts/ui_smoke.py

# Enhancement UI suite: EMPTY isolated mock DB and explicit URLs only
$env:SMOKE_FRONTEND_URL = 'http://127.0.0.1:5175'
$env:SMOKE_API_URL = 'http://127.0.0.1:8002'
.\.venv\Scripts\python.exe scripts/enhancement_ui_smoke.py
```

Module enhancement suite: **69 backend tests PASS** (32 unit,37 integration), retaining all44 earlier regression cases. TypeScript/Vite build PASS, valid OpenAPI3.0.3; **10 original +11 enhancement Chrome workflow groups PASS**, zero JS exceptions. Two independent review/fix rounds completed with no unresolved findings identified. Dependency audits report no known vulnerabilities for57 pinned Python packages (OSV) and the frontend lockfile (npm audit); this is not a guarantee against undiscovered issues. See [enhancement plan](docs/MODULE_ENHANCEMENT_PLAN.md), [enhancement report](docs/MODULE_ENHANCEMENT_REPORT.md), [test evidence](docs/TEST_REPORT.md) and historical [hardening review](docs/FINAL_REVIEW_REPORT.md). No coverage percentage/performance metric measured. Lint not configured. Screenshots use synthetic data from the real app.

## Design and delivery documents

- [Feasibility](docs/FEASIBILITY.md), [INVEST requirements and traceability](docs/requirements.md), [IA/wireframes/UX](docs/uiux.md).
- [C4 and source structure](docs/architecture.md), [ERD/data dictionary](docs/erd.md), [class UML](docs/class-diagram.md), [three sequence diagrams](docs/sequence-diagrams.md).
- [Test evidence](docs/TEST_REPORT.md), [final security/design review](docs/FINAL_REVIEW_REPORT.md), [progress](docs/PROGRESS.md), [handoff](docs/HANDOFF.md).
- [Module enhancement plan](docs/MODULE_ENHANCEMENT_PLAN.md) and [verification/review report](docs/MODULE_ENHANCEMENT_REPORT.md).

Limitations: local single-user scope; no auth, production deployment, migration system, persisted AI reasoning/suggested resolution, complete live Gemini workflow validation, performance/load testing or exhaustive accessibility audit. No new database index/schema added for this small dataset. SQLite concurrency guard protects classification; this is not a multi-user production guarantee. Final Owner Approval Gate is the delivery boundary; no push/release/publication performed.

## Portfolio CV bullets

- Built a full-stack support-ticket application with React, TypeScript, FastAPI and SQLite, including searchable/filterable/sortable paginated lists and database-derived dashboard KPIs.
- Designed a three-tier backend and documented INVEST requirements, C4 architecture, ERD, UML and a validated OpenAPI 3.0.3 contract.
- Implemented on-demand classification through independent mock/Gemini adapters, with strict structured validation, bounded retry/timeout policies, human review and stale-update protection.
- Verified the local application using69 unit/integration tests, backward-compatible OpenAPI contract checks, a production frontend build and21 real-browser workflow groups.
