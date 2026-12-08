# AI Customer Support System - v2.1 local workflow

**v2.1 feature-branch review delivery** | React / TypeScript / FastAPI / SQLite

Current branch `feature/v2.1-support-workflow` starts from released v2.0.0
`b3295e6a29e085f495466a618e88185d5b880603`. Conversation and Assignment are
implemented and published on the feature branch; awaiting **V2.1 EXTERNAL REVIEW
GATE**. Main/release tags stay unchanged; no Owner DB migration, new dependency
or Live permission.
[V2.1 design/review/evidence](docs/V2_1_REVIEW_REPORT.md).

Source delivery `135d2265402c081908f157567686afec03eda641` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48045331333):314 backend,36 frontend,94.40% combined coverage; Ruff, TypeScript, build and secret scan PASS. All fresh/upgrade synthetic migration, RBAC/ownership/concurrent claim and SQLite rollback regressions are included. Final documentation HEAD is rechecked after publication and supplied in the Owner handoff.


A portfolio support application with customer-owned tickets, a shared staff
workspace, authentication and backend authorization. The default classifier is
**deterministic rule-based Mock**, not an LLM. Offline development and tests need
**no provider API key**.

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
- Persistent SQLite data; shared UI components with responsive layouts.

| Action | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| Register publicly | CUSTOMER role only | Bootstrap only | Bootstrap only |
| Create tickets | Own tickets | No | No |
| List/read tickets | Own tickets only | Shared queue | Shared queue |
| Change status/category/priority; classify | No | Assigned tickets only | Any ticket |
| Send conversation message | Own non-resolved | Assigned non-resolved | Any non-resolved |
| Assignment | No | Claim unassigned to self | Active STAFF or unassigned |
| Edit ticket title/description | No | No | Yes |
| Delete ticket | No | No | Yes |
| View shared dashboard | No | Yes | Yes |

ADMIN uses the shared staff workspace; there is no dedicated Admin Portal or
general account-management UI in v2.0. Authorization and ticket ownership are
enforced by backend services, including direct API access.

## Local v2.1 Quickstart - Offline Mock

Prerequisites: **Python 3.13**, **Node.js 24+**, npm and Git. The following
PowerShell commands use a NEW synthetic database; no existing database is reset.
V2.1 is available on `feature/v2.1-support-workflow`; released tags still refer
to v2.0.0. Clone that feature branch or switch an existing checkout for v2.1. Setup uses the existing pinned dependencies, with no new
packages; do not reinstall when your existing environment already has them.

```powershell
# From this repository after Owner-approved v2.1 implementation:
git switch feature/v2.1-support-workflow
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location frontend
npm ci
Set-Location ..\backend
..\.venv\Scripts\python.exe -m app.v2_bootstrap --database support-v2-1-demo.db
```

Bootstrap prompts for separate ADMIN and STAFF email, display name and hidden
passwords (15-128 characters). Use synthetic identities such as
`admin@synthetic.invalid` and `staff@synthetic.invalid`; choose your own passwords.
No credentials are hardcoded or accepted as password CLI arguments. Existing
files/SQLite companions are refused: choose another NEW filename, never delete
or overwrite an Owner/v1 database. The old `scripts/seed_demo.py` targets v1,
not the authenticated v2 schema.

Start backend from `backend/` in the same terminal:

```powershell
$env:V2_DATABASE_URL = 'sqlite:///./support-v2-1-demo.db'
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
4. Log in as ADMIN to demonstrate title/description edits or confirmed deletion.
5. CUSTOMER and support messages persist after reload/restart. RESOLVED tickets
   reject messages until assigned support/ADMIN reopens them. Sent messages cannot
   be edited or deleted independently (ADMIN ticket deletion cascades its thread).
6. Reload/restart with the same DB and signing secret to retain data. A second
   CUSTOMER must not see the first customer's tickets.

[Synthetic customer portal](docs/screenshots/v2-customer-tickets.png) |
[Mobile view](docs/screenshots/v2-customer-tickets-mobile.png) |
[Ticket review](docs/screenshots/v2-ticket-review.png)

![Shared staff dashboard - historical synthetic UI evidence](docs/screenshots/v2-staff-dashboard.png)

Screenshots and prior 39 UI smoke groups are **historical evidence**. UI smoke was
not rerun for this release; the current automation environment could not start.

## Architecture and API

React/TypeScript/Vite frontend; FastAPI, SQLAlchemy and SQLite backend. Controllers
handle HTTP, services enforce policy/workflows, repositories scope database access.
No stack or three-tier architecture change in this release.

```mermaid
flowchart LR
  UI[React SPA: Customer / shared Staff-Admin] --> C[FastAPI controllers]
  C --> S[Services: Auth / Tickets / BudgetGuard]
  S --> R[Repositories]
  R --> DB[(SQLite v2)]
  S --> M[Deterministic MockClassifier]
  S -. separate approval only .-> A[Claude adapter - Live NOT VERIFIED]
```

- [C4 Context/Container/Component](docs/v2/ARCHITECTURE.md)
- [ERD and initialization/migration rules](docs/v2/DATA_MIGRATION.md)
- [Canonical OpenAPI 3.0.3](docs/v2/openapi.yaml): 16 operations under `/api/v2`;
  running Swagger `/docs`, spec `/openapi.json`.
- [INVEST requirements](docs/v2/REQUIREMENTS.md), [UML](docs/v2/UML.md),
  [UI/UX](docs/v2/UI_UX.md), [testing strategy](docs/v2/TEST_STRATEGY.md).
- Backend: `controllers/`, `services/v2/`, `repositories/`, `models/`, `schemas/`,
  `security/`. Frontend: `features/auth/`, `pages/`, `components/`,
  `hooks/`, `services/`, `types/`, `styles/`.

V2 uses its own versioned database and does not mount the auth-free legacy API.
Existing0001/unknown/v1 schemas are refused without automatic migration. Fresh
v2.1 databases use0002; the explicit migration CLI accepts synthetic lab files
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
attempts. Public registration fixes CUSTOMER; privilege creation is local first-run
bootstrap only. No plaintext passwords or hardcoded privileged accounts.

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

V2.1 local verification: **314 backend +36 frontend tests PASS**, retaining all
265 backend case IDs and29 unchanged frontend tests. Ruff/typecheck/build/pip
check PASS. Combined backend coverage **94.40%**, increased from93.69%; statements
1807/1878 (96.22%), branches315/370 (85.14%).
[V2.1 test evidence/gaps](docs/V2_1_TEST_EVIDENCE.json) and
[review report](docs/V2_1_REVIEW_REPORT.md) record49 added backend/7 frontend cases,
synthetic migration fault rollback and the two Independent Review rounds. Round1
found1 P2 SQLite DDL rollback issue; Round2 PASS after fix. Browser smoke remains
NOT VERIFIED because the Windows sandbox helper still cannot initialize.
Hosted source-delivery CI PASS: https://github.com/ngotuna23a/AiTicketManager/actions/runs/48045331333.
The final documentation HEAD is additionally checked in the Owner handoff. V2.0 release/CI evidence is
historical and linked separately above. No production or Live certification.

[Full test history](docs/TEST_REPORT.md) includes earlier failures/fixes;
[external remediation](docs/V2_EXTERNAL_REMEDIATION_REPORT.md) covers cross-tab
identity and credential compatibility. Dependency advisory audits are point-in-time
historical evidence; this release reruns pip compatibility/secret scans, not a new
advisory-database audit. No secrets, databases, browser profiles or runtime artifacts
are distributed in the release.

## Known limitations and roadmap

- Claude Live authentication/output/usage/persistence/geography and actual invoice:
  **NOT VERIFIED**,0 requests. No key/adapter defect was established. Prior Live
  authorization is revoked; future verification needs separate Owner approval.
- **Production readiness NOT VERIFIED**: no hosted deployment, TLS/proxy operations,
  formal penetration/load/WCAG certification, MFA, email verification or recovery.
- SQLite single-node limits, refresh-race re-login and token/throttle maintenance
  remain operational concerns. App caps are local controls; Mock needs human review.
- No automatic import/migration of existing Owner/v1 data. Fresh v2 setup only.
- v2.1 implemented locally: Ticket Conversation and Assignment, pending review.
  Admin lookup shows the first100 active STAFF entries only; no account CRUD.
- v2.2 roadmap: dedicated Admin Portal, Account Management and employee management.
  These v2.2 features remain unimplemented.

MIT licensed. See [LICENSE](LICENSE). Stop at **V2.1 EXTERNAL REVIEW GATE**; no automatic rollout or roadmap implementation.
