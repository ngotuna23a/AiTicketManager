# AI Customer Support System — v2.0 review delivery

Published budget-bound checkpoint: the context-bound adjustment and offline
regressions passed; the approved single-request $0.55 reservation is conditional
on the uncached request contract. Workspace Global is **PASS from Owner Console
evidence** (storageUS and inferenceGlobal are distinct); no Admin API verification.
Claude Live remains **NOT
VERIFIED**,0 requests. See [bound resolution](docs/CLAUDE_BUDGET_BOUND_RESOLUTION.md)
and [evidence](docs/CLAUDE_BUDGET_BOUND_EVIDENCE.json). Awaiting **FINAL BUDGET
EXTERNAL REVIEW GATE**; no new Live execution is authorized here.

Previous Claude E2E: **NOT VERIFIED — mandatory preflight blocked**,0 Live requests.
Model/rates/output controls and offline safety tests passed; a conservative full
billable input-token bound (including provider-added format instructions) was
not verified. No key was read and no Live runtime/grant started. See
[Claude E2E report](docs/CLAUDE_E2E_REPORT.md) and
[sanitized evidence](docs/CLAUDE_E2E_EVIDENCE.json). Offline MVP remains verified.

Source-delivery commit `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260):265 backend,29 frontend,93.69% combined coverage, Ruff, TypeScript, build and secret scan. This documentation handoff changes no source/tests/dependencies. Final documentation HEAD is rechecked after publication; exact final SHA/run are supplied in the Owner handoff.

Auth/RBAC and a Customer Portal extend the existing support workspace, retaining
React/TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and backend three-tier design.
The v2 implementation is published on `feature/v2.0-customer-support`; the current
budget delivery awaits **FINAL BUDGET EXTERNAL REVIEW GATE**. Published v1.0.0
remains the accepted Offline MVP archived below.

![Shared Staff dashboard, synthetic data](docs/screenshots/v2-staff-dashboard.png)

- CUSTOMER registers, creates requests and tracks only their own tickets.
- STAFF uses the shared queue, filters/pagination, workflow and explicit Mock/
  human AI review. ADMIN uses the same UI, additionally editing text/deleting.
  Backend ownership/authorization remain mandatory regardless of UI visibility.
- Argon2id, short JWTs checked against DB sessions/current roles, rotating hashed
  refresh tokens, CSRF/Origin checks and persisted login throttles. Browser access
  tokens stay in memory, never localStorage/sessionStorage/URLs.
- Cross-tab login/logout and mismatching refresh require explicit login. A
  nonsecret per-tab canonical user ID/sign-in barrier pins reload identity;
  no token, password or email is stored. Same-account reload/new-tab restoration
  remains supported.
- Haiku-only ClaudeClassifier with strict schema, timeout, one-attempt guard and
  durable Owner grants/cost reservations/idempotency. **Mock default; no Live call
  or real provider-key lookup during implementation.**
- No Conversation, Assignment, Admin Portal or general Account Management in
  v2.0. Initial privileged identities use prompted first-run setup; public signup
  can never choose STAFF/ADMIN. Later features belong to v2.1/v2.2.

## v2 local Quickstart — Mock, no provider key

Use the approved local `feature/v2.0-customer-support` checkout. It is not pushed;
a GitHub clone currently supplies v1, not these local changes. Python3.13 and
Node24+ remain prerequisites. Install pinned dependencies locally, then bootstrap
a **NEW** database:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location frontend
npm ci
Set-Location ..\backend
..\.venv\Scripts\python.exe -m app.v2_bootstrap --database support-v2-demo.db
```

Choose initial ADMIN/STAFF email, display name and hidden password when prompted.
No default account/password and no password CLI arguments. Existing files are
refused: choose another NEW filename, never delete/reset an Owner/v1 DB.

Backend terminal, from backend/:

```powershell
$env:V2_DATABASE_URL = 'sqlite:///./support-v2-demo.db'
$env:V2_JWT_SECRET = (& ..\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))")
$env:V2_COOKIE_SECURE = 'false'
$env:FRONTEND_ORIGIN = 'http://127.0.0.1:5173'
$env:AI_MODE = 'mock'
$env:V2_LIVE_APPROVED = 'false'
..\.venv\Scripts\python.exe -m uvicorn app.v2_main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

Keep the same separate JWT signing secret and DB path across restarts. Do not
print/commit it or reuse a provider key. Insecure cookies require explicit
loopback HTTP development; deployment requires TLS/Secure cookies and approval.
These commands do **not** load backend/.env. Owner's existing Claude configuration
stays private for a separately approved Live runtime; no key reentry is needed.
[Safe template](backend/v2.env.example); do not overwrite actual `.env` or the
Owner-modified `.env.example`.

Frontend terminal, from frontend/:

```powershell
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000'
$env:VITE_APP_VERSION = 'v2'
npm run dev
```

Use127.0.0.1 consistently. Register a CUSTOMER, create a synthetic request, sign
out, then sign in with the prompted STAFF/ADMIN identity. If ports are occupied,
leave existing servers alone; use free ports/new DB and matching origin settings.
VITE_API_BASE_URL is an origin without `/api/v2`. Vite ignores env files and
exposes only the two public configuration prefixes; no browser key-entry field.

## v2 contract, verification and limits

API `/api/v2`, [canonical OpenAPI3.0.3](docs/v2/openapi.yaml),12 operations;
Swagger `/docs`, spec `/openapi.json`. String signed64 IDs; expected-version
mutations. V2 never mounts auth-free v1 routes. Explicit VITE_APP_VERSION=v1 plus
app.main:app retains the compatibility lane with a separate DB/process.

```powershell
.\.venv\Scripts\python.exe -m ruff check .
Set-Location backend
..\.venv\Scripts\python.exe -m coverage run --rcfile=../pyproject.toml -m pytest -q
..\.venv\Scripts\python.exe -m coverage report --rcfile=../pyproject.toml --fail-under=80
Set-Location ..\frontend
npm test
npm run typecheck
npm run build
```

The119 original backend/5 frontend tests remain; additional auth/ownership/
provider/budget tests use synthetic DBs/fake transports. Current implementation,
test/security reports and handoff record actual results, missed branches and
review fixes. No v2 hosted-CI or real Claude auth/accuracy claim before verification.

Current R3/R4 remediation: **258 backend +29 frontend tests PASS**, retaining
the reviewed228/14 baseline; Ruff/typecheck/build PASS. Coverage combined93.60%,
statements95.72%, branches82.52%. Fresh Chrome smoke:23 v2 +16 legacy groups PASS,
no JavaScript exceptions or Live requests. Remediation review Round2 PASS after
fixing the reload/listener-gap variant with a per-tab canonical identity pin.
These fixes remain local/unpublished pending Remediation Git Approval; hosted
CI at22cf8fa verifies the historical228/14 baseline. Current evidence:
[remediation report](docs/V2_EXTERNAL_REMEDIATION_REPORT.md),
[test/security evidence](docs/V2_EXTERNAL_REMEDIATION_EVIDENCE.json).
[Implementation report](docs/V2_IMPLEMENTATION_REPORT.md),
[test evidence and uncovered branches](docs/V2_TEST_EVIDENCE.json),
[security audit](docs/V2_SECURITY_AUDIT.md),
[review/fixes](docs/V2_INDEPENDENT_REVIEW.md).

Design: [scope](docs/v2/V2_0_SCOPE.md), [architecture](docs/v2/ARCHITECTURE.md),
[ERD/migration](docs/v2/DATA_MIGRATION.md), [security](docs/v2/SECURITY_MODEL.md),
[UML](docs/v2/UML.md), [UI/UX](docs/v2/UI_UX.md), [testing](docs/v2/TEST_STRATEGY.md).
[Claude Live plan](docs/CLAUDE_LIVE_VERIFICATION_PLAN.md) requires new explicit
Owner approval and bounded quota; it has not been executed. Gemini stays unchanged
in v1; v2 Gemini admission fails closed pending billing verification. No paid
fallback. Budget env variables are not enforcement or a vendor invoice guarantee.

R4 credential compatibility: `ANTHROPIC_API_KEY` is primary, `CLAUDE_API_KEY` a
legacy alias; equal dual values accepted, conflicting nonempty values rejected
without values in errors. Resolution stays lazy after provider/budget approval.
Other historical `CLAUDE_*` tuning/budget variables do not override fixed security
constraints; see [remediation/configuration report](docs/V2_EXTERNAL_REMEDIATION_REPORT.md).
Do not read/edit Owner env or reenter the key for offline development/tests.

Single-node portfolio MVP; no production hosting, MFA/email verification/recovery
or penetration-test claim. No Owner database migration/import has been performed.

---
## Archived v1.0.0 release reference — Desk / AI Ticket Management

The following section documents the immutable published v1 tag, not this v2
working tree. Clone that tag before following its single-user commands.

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
