# AI Customer Support System - v2.2.0

**Hosted Mock demo:** [https://support-web-production-f3d185f1.up.railway.app](https://support-web-production-f3d185f1.up.railway.app)
[Railway deployment evidence / Owner guide](docs/RAILWAY_DEPLOYMENT.md).
Separate deployment branch `deploy/railway-v2.2` (v2.2.0 baseline unchanged).
Runs on Railway without a local server/laptop; availability depends on Trial
credit/plan and auto-sleep may cause a cold start. Use synthetic data only.
Public CUSTOMER/STAFF demo accounts are listed below;ADMIN credentials remain
private. Visitors may also register their own synthetic CUSTOMER account. HTTP/API Customer/Staff/Admin workflows,
HTTPS cookies, direct routes, real restart and redeploy persistence PASS.
Browser UI smoke and production readiness remain NOT VERIFIED. Live requests0.
Deployment verification:374 backend +44 frontend tests PASS (all410 release
regressions retained +8 deployment tests); combined backend coverage93.46%
including the new startup wrapper. Released core metrics below remain410/94.68%.

## Try the hosted demo - no registration required

Open [the public website](https://support-web-production-f3d185f1.up.railway.app) and sign in using one of these intentionally
shared, synthetic accounts:

| Role | Email | Password | Explore |
|---|---|---|---|
| CUSTOMER | `customer@demo.invalid` | `DemoSupport2026!` | Own sample tickets,tracking and conversation |
| STAFF | `staff@demo.invalid` | `DemoSupport2026!` | Shared queue/dashboard,claim unassigned tickets,Mock classification and replies |

Sign out before switching roles. Two fake tickets are ready:one is assigned to
Demo Staff with a Mock classification/support reply;the other can be claimed.
These accounts are public and shared. Use fake data only;other visitors may change
sample data. They are not default credentials for local bootstrap or production.
**ADMIN remains private**;account management and administrative actions can be
shown by the Owner during a walkthrough. CUSTOMER/STAFF are denied admin APIs.
No shared ADMIN login,privilege bypass,reset service or application change was added.

**v2.2.0 - Complete Portfolio MVP** | React / TypeScript / Vite / FastAPI / SQLAlchemy / SQLite

All approved Core Modules are complete: Authentication/RBAC, Customer Portal,
Staff workflow, Conversation, Assignment, Admin Portal and Account Management.
**410 automated tests PASS** (366 backend +44 frontend), with **94.68% combined
backend coverage**. Final External Review PASS within offline scope at
`c0629a6b9626552bb9a36e2954cd243d4e20c015`; release preparation changes docs only.

[Release / final main-tag-PR-CI receipt](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.2.0) |
[Release notes and CV summary](docs/V2_2_RELEASE_NOTES.md) |
[Reviewed implementation](docs/V2_2_REVIEW_REPORT.md) |
[Test evidence and coverage gaps](docs/V2_2_TEST_EVIDENCE.json).

A portfolio support application with customer-owned tickets, a shared staff
workspace, authentication and backend authorization. The default classifier is
**deterministic rule-based Mock**, not an LLM. Offline development and tests need
**no provider API key**.

Customers submit and track their own requests. Staff claim unassigned tickets
or receive an ADMIN assignment, exchange plain-text messages, review Mock labels
and resolve the request. ADMIN oversees the shared dashboard, ticket workflow
and account permissions. Backend ownership, roles, versions and active sessions
authorize each operation; hiding a control in the UI is not the security boundary.

![CI](https://github.com/ngotuna23a/AiTicketManager/actions/workflows/ci.yml/badge.svg?branch=main)

[v2.0 release archive](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.0.0) |
[v2.0 release notes](docs/V2_RELEASE_NOTES.md) | [v2.0 release evidence](docs/V2_RELEASE_EVIDENCE.json) |
[Security audit](docs/V2_SECURITY_AUDIT.md)

Claude Live is **NOT VERIFIED**: the approved E2E stopped at a Windows sandbox
helper failure before UI automation initialized. Actual Claude Live requests: **0**.
This is not evidence of an API key or adapter failure. Owner revoked Live
permission for this release. **Production readiness is NOT VERIFIED.**

## Features and permissions

- Public CUSTOMER registration, login, logout and own-ticket tracking.
- Staff queue with search, filters, sorting, pagination and dashboard statistics.
- Status transitions, optimistic versions, delete confirmation and safe errors.
- Mock category/priority/summary plus explicit human review of classification.
- Immutable plain-text ticket conversations with sender/time, cursor pagination
  and no replies on RESOLVED tickets.
- ADMIN assigns/reassigns/unassigns active STAFF; STAFF claims unassigned tickets.
  Assigned STAFF only can process/classify/reply; shared queue/dashboard remain.
- Ticket list includes assignee and All/My tickets/Unassigned filters.
- ADMIN account search/role-state filters/pagination, STAFF creation and versioned
  role/activation changes. Concurrency-safe last-active-ADMIN guard and immediate
  all-session revocation; reactivation requires a fresh login.
- Persistent SQLite data; shared UI components with responsive layouts.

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

ADMIN navigation opens `/admin` (the existing Dashboard), `/admin/accounts`
(Account Management), and existing shared Ticket screens. Backend services enforce
ADMIN-only operations and ticket ownership independently of UI visibility.

## v2.2.0 Quickstart - Offline Mock (no API key)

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
cookies only on explicit loopback HTTP. Production TLS/cookie/Origin deployment
configuration has not been verified. These commands do **not** load `backend/.env`.
Do not overwrite private configuration. [Public v2 template](backend/v2.env.example).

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

## Synthetic demo

1. Register a CUSTOMER in the UI; public signup cannot select STAFF/ADMIN.
2. Create a synthetic request, for example a duplicate subscription charge.
3. Sign out and log in as the prompted STAFF account. Filter/open that ticket,
   claim it first (or have ADMIN assign it), send a plain-text reply, then
   select Classify in Mock mode, review category/priority/summary, then edit
   allowed fields and advance its status.
4. Log in as ADMIN to demonstrate assignment, title/description edits and the
   reused Dashboard. Open Accounts, create another
   STAFF using an explicit password, filter accounts, change a role/active state
   and verify that prior sessions require a new login. Final active ADMIN cannot
   be demoted/deactivated; stale edits require reload. No user deletion/reset.
5. CUSTOMER and support messages persist after reload/restart. RESOLVED tickets
   reject messages until assigned support/ADMIN reopens them. Sent messages cannot
   be edited or deleted independently (ADMIN ticket deletion cascades its thread).
6. Reload/restart with the same DB and signing secret to retain data. A second
   CUSTOMER must not see the first customer's tickets.

[Synthetic customer portal](docs/screenshots/v2-customer-tickets.png) |
[Mobile view](docs/screenshots/v2-customer-tickets-mobile.png) |
[Ticket review](docs/screenshots/v2-ticket-review.png)

![Shared staff dashboard - historical synthetic UI evidence](docs/screenshots/v2-staff-dashboard.png)

Screenshots and prior 39 UI smoke groups are **historical evidence** from earlier
synthetic runs. Browser UI smoke was not rerun for v2.2.0 and remains
**NOT VERIFIED**. No sandbox investigation belongs to this release.

## Architecture and API

React/TypeScript/Vite frontend; FastAPI, SQLAlchemy and SQLite backend. Controllers
handle HTTP, services enforce policy/workflows, repositories scope database access.
No stack or three-tier architecture change in this release.

```mermaid
flowchart LR
  UI[React SPA: Customer / Staff / Admin] --> C[FastAPI controllers]
  C --> S[Services: Auth / Tickets / BudgetGuard]
  S --> R[Repositories]
  R --> DB[(SQLite v2)]
  S --> M[Deterministic MockClassifier]
  S -. separate approval only .-> A[Claude adapter - Live NOT VERIFIED]
```

- [C4 Context/Container/Component](docs/v2/ARCHITECTURE.md)
- [ERD and initialization/migration rules](docs/v2/DATA_MIGRATION.md)
- [Canonical OpenAPI 3.0.3](docs/v2/openapi.yaml): 19 operations under `/api/v2`;
  running Swagger `/docs`, spec `/openapi.json`.
- [INVEST requirements](docs/v2/REQUIREMENTS.md), [UML](docs/v2/UML.md),
  [UI/UX](docs/v2/UI_UX.md), [testing strategy](docs/v2/TEST_STRATEGY.md).
- Backend: `controllers/`, `services/v2/`, `repositories/`, `models/`, `schemas/`,
  `security/`. Frontend: `features/auth/`, `pages/`, `components/`,
  `hooks/`, `services/`, `types/`, `styles/`.

V2 uses its own versioned database and does not mount the auth-free legacy API.
Existing0001/unknown/v1 schemas are refused without automatic migration. Fresh
v2.1/v2.2 databases use0002 (no v2.2 migration); the explicit migration CLI accepts synthetic lab files
only. See the migration guide for backup/rollback and the historical metadata
dependency; do not migrate or copy/hardlink an Owner DB for this task. Canonical signed64
IDs travel as strings; mutations require expected versions. Revert an application
checkout only with its compatible DB/backup; no Owner DB migration or destructive
rollback is included. The separate legacy v1 lane remains documented by
[release v1.0.0](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v1.0.0).

## Authentication and security boundaries

Argon2id password hashing; short-lived JWT access tokens (15 minutes) validated
against active DB sessions/current roles; rotating hashed refresh tokens
(default 7 days). Logout revokes the server session and clears browser state.
Origin/CSRF checks protect refresh/logout, and persisted throttles bound login
attempts. Public registration fixes CUSTOMER. First-run bootstrap creates the initial
ADMIN/STAFF; authenticated ADMIN can create STAFF and change roles/states via
strict versioned APIs. Last active ADMIN is protected within a serialized SQLite
transaction; effective changes revoke every target session atomically. No-op
patches do not revoke/increment. Reactivation does not revive old sessions.
No plaintext passwords, hardcoded privileged accounts, password reset or user deletion.

Browser access tokens stay in memory. A nonsecret per-tab identity pin/sign-in
barrier handles cross-tab refresh races and requires explicit login on mismatch.
Backend ownership checks prevent IDOR/BOLA independently of UI visibility.
[Security model](docs/v2/SECURITY_MODEL.md) and [audit](docs/V2_SECURITY_AUDIT.md)
describe tested controls and remaining operational risks; tests are not a formal
penetration test or production certification.

## AI adapters and persistent Budget Guard

Mock works independently in development, tests and CI; it is a deterministic
EN/VI rule classifier with known ambiguous/negation/priority limitations.
[Baseline and holdout evaluation](docs/FINAL_AI_QUALITY_REPORT.md) reports synthetic
results and mistakes; those results are not general-world LLM accuracy.

ClaudeClassifier retains exact `claude-haiku-5-5`, strict output validation,
timeout, retries0, one physical send, no redirect or paid fallback. The primary
`ANTHROPIC_API_KEY` and legacy `CLAUDE_API_KEY` aliases are resolved lazily only
after approved runtime and budget gates; conflicting values fail safely. Do not
enter keys in chat/frontend or enable Live for this release. Gemini's legacy
adapter remains; v2 Gemini paid admission is closed pending separate verification.

Persisted grants, atomic reservations, idempotency and usage settlement prevent
automatic duplicate dispatch. Unknown usage keeps the reservation. Documented
input policy 1M/output 1024 gives conservative estimated 502,560 microUSD at the
reviewed upper text rates; approved design reservation 550,000, one request,
global application cap $5/usable $4 per database. No Live grant was created for E2E.
Global inference is Owner Console evidence, not Admin API verification. Cache/geo
modifiers invalidate that estimate. The ledger/env settings are **not a provider
invoice hard cap**, nor an account-wide limit on other applications/databases.
[Bound proof](docs/CLAUDE_BUDGET_BOUND_RESOLUTION.md),
[Live history](docs/CLAUDE_E2E_REPORT.md), [sanitized evidence](docs/CLAUDE_E2E_EVIDENCE.json).

## Tests and release evidence

From repository root, after the setup above:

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

V2.2 final local results, baseline retention, measured coverage and gaps are in
[V2_2_TEST_EVIDENCE.json](docs/V2_2_TEST_EVIDENCE.json) and the
[review report](docs/V2_2_REVIEW_REPORT.md). New tests cover ADMIN/RBAC, final-admin
and stale-version concurrency, rollback, all-session revocation/refresh denial,
reactivation, assignment compatibility, explicit Argon2id credentials and JSX
escaping. [Reviewed exact-HEAD hosted CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48060088686)
passed366 backend/44 frontend at94.68% coverage. Final feature, PR and merged-main
CI must all pass before publication; their exact SHAs/run URLs appear in the
[Release execution receipt](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.2.0).
Ruff, TypeScript, build and secret scan PASS. Combined coverage measures legacy
and v2 backend app modules, not frontend/migration-script coverage. Browser UI
smoke remains NOT VERIFIED; JSX server-render tests are not browser E2E.

[Full test history](docs/TEST_REPORT.md) includes earlier failures/fixes;
[external remediation](docs/V2_EXTERNAL_REMEDIATION_REPORT.md) covers cross-tab
identity and credential compatibility. Dependency advisory audits are point-in-time
historical evidence; this release reruns pip compatibility/secret scans, not a new
advisory-database audit. No secrets, databases, browser profiles or runtime artifacts
are distributed in the release.

## Known limitations

- Claude Live authentication/output/usage/persistence/geography and actual invoice:
  **NOT VERIFIED**,0 requests. No key/adapter defect was established. Prior Live
  authorization is revoked; future verification needs separate Owner approval.
- **Production readiness NOT VERIFIED**: no formal production audit, TLS/proxy operations,
  formal penetration/load/WCAG certification, MFA, email verification or recovery.
- SQLite single-node limits, refresh-race re-login and token/throttle maintenance
  remain operational concerns. App caps are local controls; Mock needs human review.
- No automatic import/migration of existing Owner/v1 data. Fresh v2 setup only.
- v2.1 delivered Conversation/Assignment; the assignment selector still returns
  the first100 active STAFF. Account Management has separate paginated search.
- v2.2.0 completes the final approved Portfolio functional scope, including
  Admin Portal and Account Management. Core Module development is complete.
- Account email/name/password changes, recovery/MFA and hard-delete are outside
  scope. Account changes preserve historical assignment references; ADMIN can reassign.

MIT licensed. See [LICENSE](LICENSE). Functional development is complete.
The v2.2.0 release added no deployment or further modules. The separate Railway
deployment branch provides the hosted Mock demo above; Live remains unverified.
