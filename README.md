# AI Customer Support System

A full-stack portfolio application for customer requests, staff support workflows
and account administration. **v2.2.0 - Complete Portfolio MVP.**

**[Live Mock demo](https://support-web-production-f3d185f1.up.railway.app)** |
[Release](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.2.0) |
[Documentation](docs/README.md) | [OpenAPI](docs/v2/openapi.yaml)

**Stack:** Python, FastAPI, React, TypeScript, Vite, SQLAlchemy, SQLite, JWT,
Argon2id, Docker, Railway and GitHub Actions.

Customers submit and track their own tickets. Staff claim or receive assigned
work, review classification, exchange messages and resolve requests. Admins
manage assignments and account permissions through the existing workspace.
The Mock classifier is deterministic and supports English/Vietnamese; it is
**not an LLM**. Claude/Gemini adapters remain implemented, but paid Live mode
is disabled on the hosted demo. Claude Live and production readiness are
**NOT VERIFIED**.

## Try the hosted demo

No registration required. These are intentionally public, shared synthetic accounts:

| Role | Email | Password |
|---|---|---|
| CUSTOMER | `customer@demo.invalid` | `DemoSupport2026!` |
| STAFF | `staff@demo.invalid` | `DemoSupport2026!` |

Open [the website](https://support-web-production-f3d185f1.up.railway.app), sign in
as CUSTOMER to inspect sample requests and conversation, then sign out and use
STAFF to explore the queue, assignment filters, saved Mock results and dashboard.
STAFF can claim unassigned tickets, then classify or reply. Use fake data only;
other visitors can change shared samples and there is no automatic reset.
**ADMIN remains private** and is available for an Owner-led walkthrough only.

The demo runs independently of the Owner's laptop. Serverless sleep/wake was
verified; a cold start may delay the first visit. One replica, 0.5 vCPU / 0.5 GB
RAM cap and a persistent 500 MB SQLite Volume. Trial credit/expiry can stop the
site; storage can consume credit while sleeping. No keep-alive or paid upgrade.
Hard Usage Limit was unavailable within the $5 Trial budget; see the
[deployment guide](docs/RAILWAY_DEPLOYMENT.md) for dated evidence and cost limits.
Deployment source is on `deploy/railway-v2.2`; `main` contains the released core
and public demo documentation. They are deliberately separate.

## Screenshots

Captured from the actual hosted UI on **2026-12-10**, using shared demo accounts.

![Hosted staff dashboard](docs/screenshots/v2-2-hosted-staff-dashboard.png)

[Customer tickets](docs/screenshots/v2-2-hosted-customer-tickets.png) |
[Mobile](docs/screenshots/v2-2-hosted-customer-mobile.png) |
[Customer conversation](docs/screenshots/v2-2-hosted-customer-conversation.png) |
[Staff queue](docs/screenshots/v2-2-hosted-staff-queue.png) |
[Assignment, classification and replies](docs/screenshots/v2-2-hosted-staff-ticket.png) |
[Login](docs/screenshots/v2-2-hosted-login.png)

[Capture inventory and verification scope](docs/screenshots/README.md).
Older images are retained as historical evidence, not current screenshots.

## Features and permissions

Search, filtering, sorting and pagination; versioned status updates; immutable
plain-text conversations; staff claim/admin assignment; dashboard KPIs; and
ADMIN account search, STAFF creation, role changes and activation controls.
Backend RBAC and ownership checks apply independently of UI visibility.

| Action | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| Register publicly | CUSTOMER role only | ADMIN-created or bootstrap | ADMIN promotion or bootstrap |
| Create tickets | Own tickets | No | No |
| List/read tickets | Own tickets only | Shared queue | Shared queue |
| Change status/category/priority; classify | No | Assigned tickets only | Any ticket |
| Send conversation message | Own non-resolved | Assigned non-resolved | Any non-resolved |
| Assignment | No | Claim unassigned to self | Active STAFF or unassigned |
| Edit ticket title/description | No | No | Yes |
| Delete ticket | No | No | Yes |
| View shared dashboard | No | Yes | Yes |
| List accounts / create STAFF / change role-state | No | No | Yes |


## Quickstart - Offline Mock, no API key

Prerequisites: **Python 3.13**, **Node.js 24+**, npm and Git. The following
PowerShell commands use a NEW synthetic database; no existing database is reset.
Clone the released tag below. Setup uses the existing pinned dependencies; do
not reinstall when your existing environment already has them.

```powershell
git clone https://github.com/ngotuna23a/AiTicketManager.git
Set-Location AiTicketManager
git checkout v2.2.0
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location frontend
npm ci
Set-Location ..\backend
..\.venv\Scripts\python.exe -m app.v2_bootstrap --database support-v2-2-demo.db
```

For an existing v2.2.0 checkout, skip clone/checkout and run the same bootstrap/start
commands below. Bootstrap prompts for separate ADMIN and STAFF email, display name and hidden
passwords (15-128 characters). Use synthetic identities such as
`admin@synthetic.invalid` and `staff@synthetic.invalid`; choose your own passwords.
No credentials are hardcoded or accepted as password CLI arguments. Existing
files/SQLite companions are refused: choose another NEW filename, never delete
or overwrite an Owner/v1 database. The old `scripts/seed_demo.py` targets v1,
not the authenticated v2 schema.

Start backend from `backend/` in the same terminal:

```powershell
$env:V2_DATABASE_URL = 'sqlite:///./support-v2-2-demo.db'
$env:V2_JWT_SECRET = (& ..\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))")
$env:V2_COOKIE_SECURE = 'false'
$env:FRONTEND_ORIGIN = 'http://127.0.0.1:5173'
$env:AI_MODE = 'mock'
$env:V2_LIVE_APPROVED = 'false'
..\.venv\Scripts\python.exe -m uvicorn app.v2_main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

Keep the separate JWT signing secret and database path across restarts; do not
print, commit or reuse it as a provider credential. The assignment above captures
the generated value in the process environment. This demo permits non-Secure
cookies only on explicit loopback HTTP. The hosted Railway demo separately verifies HTTPS cookies and same-origin
configuration; this is not production certification. These commands do **not** load `backend/.env`.
Do not overwrite private configuration. [Public v2 template](backend/v2.env.example).
[Frontend template](frontend/.env.example) documents public build settings only.
[Legacy backend template](backend/.env.example) distinguishes v1 from optional v2
Claude settings; unsupported tuning variables cannot override fixed safety limits.

Start frontend in a second terminal from `frontend/`:

```powershell
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000'
$env:VITE_APP_VERSION = 'v2'
npm run dev
```

Open **http://127.0.0.1:5173**. Use 127.0.0.1 consistently for cookie/origin checks.
If ports are busy, keep existing servers running; select unused ports and match
`FRONTEND_ORIGIN`, `VITE_API_BASE_URL` and the frontend `--port` option.
VITE_API_BASE_URL is an origin without `/api/v2`. Vite ignores env files and
exposes only the public API-origin/app-version prefixes; no API key goes to UI.


## Architecture and security

```mermaid
flowchart LR
  UI[React SPA: Customer / Staff / Admin] --> C[FastAPI controllers]
  C --> S[Services: Auth / Tickets / BudgetGuard]
  S --> R[Repositories]
  R --> DB[(SQLite)]
  S --> M[Deterministic MockClassifier]
  S -. separate approval only .-> A[Claude adapter: Live NOT VERIFIED]
```

- Argon2id passwords; 15-minute JWT access tokens; rotating hashed refresh tokens
  with a default 7-day lifetime. Logout revokes the server session.
- Active-session/current-role validation, ticket ownership, Origin/CSRF checks,
  login throttling and fail-closed cross-tab identity handling.
- Public registration creates CUSTOMER only. Account role/state changes revoke
  all sessions; reactivation needs a new login. Concurrent changes cannot remove
  the last active ADMIN. Canonical IDs are strings; updates check expected versions.
- SQLite persists users, sessions, tickets, conversations and the AI budget ledger.
  Fresh setup uses schema0002; no automatic Owner/v1 migration. Explicit synthetic
  upgrade/rollback procedures are in the migration guide.

[C4 architecture](docs/v2/ARCHITECTURE.md) |
[ERD and migrations](docs/v2/DATA_MIGRATION.md) |
[OpenAPI 3.0.3](docs/v2/openapi.yaml) |
[Security model](docs/v2/SECURITY_MODEL.md) |
[Security audit](docs/V2_SECURITY_AUDIT.md)

## AI providers and budget controls

Mock runs independently without credentials in development, tests and CI.
[Baseline/holdout evaluation](docs/FINAL_AI_QUALITY_REPORT.md) reports measured
synthetic results and mistakes; these do not establish real-world LLM accuracy.

The Claude adapter retains Haiku-only configuration, strict structured validation,
timeout, zero SDK retries, one physical send and no paid fallback. Credentials
are resolved lazily after approval/budget gates; conflicting aliases fail closed.
Do not put provider keys in the frontend, chat or Git. Gemini paid admission in
v2 remains closed pending separate verification.

The persisted Budget Guard uses grants, atomic reservations, idempotency and usage
settlement. Unknown usage retains its reservation. These are application controls,
**not a provider invoice hard cap**. Live execution requires separate Owner
approval. [Budget-bound assumptions](docs/CLAUDE_BUDGET_BOUND_RESOLUTION.md) and
[Claude verification history](docs/CLAUDE_E2E_REPORT.md) preserve the exact limits
and blocked-preflight evidence. This update made no Live request.

## Verification

| Scope | Verified result | Evidence |
|---|---|---|
| Released core / main CI | 366 backend +44 frontend =410 tests; backend combined coverage94.68% | [Main CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48458294802), [release evidence](docs/V2_2_TEST_EVIDENCE.json) |
| Separate deployment implementation | 374 backend +44 frontend =418 tests; coverage93.46% including startup wrapper | [Deployment evidence](docs/RAILWAY_DEPLOYMENT_EVIDENCE.json) |
| Hosted read-only browser pass, 2026-12-10 | 8 focused checks, 7 screenshots, no JS exceptions; mobile390px without document overflow | [Screenshot inventory](docs/screenshots/README.md) |

Full automated suites were **not rerun for this documentation-only update**.
The new browser pass covers Customer/Staff login, lists/detail/conversation views,
Dashboard reload, STAFF admin-route denial and sign-out. It does not reverify
ADMIN interactions, Ticket writes, claim/classify/reply mutations, comprehensive
accessibility or load behavior. Historical API/restart/redeploy evidence stays
separate. Dependency advisory audits are point-in-time, not a fresh audit.

From repository root, after Quickstart:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pip check
Set-Location backend
..\.venv\Scripts\python.exe -m coverage run --rcfile=../pyproject.toml -m pytest -q
..\.venv\Scripts\python.exe -m coverage report --rcfile=../pyproject.toml --fail-under=80
Set-Location ..\frontend
npm test
npm run typecheck
npm run build
```


[Test report](docs/TEST_REPORT.md) | [Review findings](docs/V2_2_REVIEW_REPORT.md) |
[Testing strategy](docs/v2/TEST_STRATEGY.md)

## Known limitations

- Claude Live and production readiness remain NOT VERIFIED; no new provider request.
- Shared public accounts and mutable synthetic examples; no automatic reset.
- SQLite single-node deployment; Trial expiry/credit and cold-start constraints.
- Assignment lookup returns the first100 active STAFF; account search is paginated.
- No password reset, email verification, MFA, account hard-delete, attachments,
  notifications, WebSocket or chatbot. Functional Portfolio scope is complete.
- No automatic Owner database migration; preserve database and signing secret
  together when operating or restoring a demo.

MIT licensed. See [LICENSE](LICENSE). Current [progress](docs/PROGRESS.md) and
[handoff](docs/HANDOFF.md) link to archived development history.
