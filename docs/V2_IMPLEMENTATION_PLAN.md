# v2 Staged Delivery Plan — v2.0 implementation delivered locally

Current checkpoint2026-12-08: Owner subsequently approved v2.0 implementation,
pinned dependencies and one read-only reviewer/two rounds. Approved subset is
[V2_0_SCOPE.md](v2/V2_0_SCOPE.md); Research → Design → Implementation → Testing →
Independent Review → Fix completed locally.228 backend/14 frontend tests PASS,
Round2 review PASS. See [implementation report](V2_IMPLEMENTATION_REPORT.md),
[test evidence](V2_TEST_EVIDENCE.json), [security audit](V2_SECURITY_AUDIT.md).
Current gate: **V2.0 Final Implementation Review Gate**. No Git delivery, Live
request or Owner DB migration is authorized/performed. v2.1/v2.2 remain deferred.

---
## Archived approval draft / estimates

Date: 2026-12-08. Project: **AI Customer Support System**.
Decision: GO WITH CONDITIONS; **no implementation authorized by this document**.
Preserve React/TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and backend 3-tier.
Current gate: **V2.0 Implementation Approval Gate**. Owner-approved v1 release
operations do not authorize v2 code, dependencies, Live requests or data migration.

## Design package and traceability

| Artifact | Review focus |
|---|---|
| [Requirements](v2/REQUIREMENTS.md) | INVEST stories, measurable AC and test mapping |
| [UI/UX](v2/UI_UX.md) | IA, screen hierarchy, states, accessibility |
| [Architecture](v2/ARCHITECTURE.md) | C4 Context/Container/Component; folder boundaries; legacy isolation |
| [Data migration](v2/DATA_MIGRATION.md) | ERD, constraints/indexes, safe new DB and import/rollback |
| [Security](v2/SECURITY_MODEL.md) | Auth/RBAC, threat model, privacy and budget enforcement |
| [OpenAPI 3.0.3](v2/openapi.yaml) | Proposed secured v2 HTTP contract; separate from v1 contract |
| [UML](v2/UML.md) | Class responsibilities and login/refresh/claim/classify sequences |
| [Test strategy](v2/TEST_STRATEGY.md) | Frozen regression lane and new security/provider/budget tests |

These eight paths and the two V2 reports form the separate local v2 design
whitelist, **excluded from the seven-path v1 release commit**. The eight artifacts
describe the full target backlog; the version boundaries below supersede their
earlier all-in-one v2.0 labeling. Existing v1 contracts remain unchanged. Before
coding a version, derive its concrete ERD/OpenAPI/UI subset and approve it; do not
ship deferred routes/tables just because they appear in the full blueprint.

## Version boundaries and effort

| Release | Included / standalone behavior | Human-only hours | AI-assisted hours |
|---|---|---:|---:|
| v2.0 | Auth/RBAC, own-ticket portal, shared authenticated Staff UI, ADMIN role without dedicated portal, Claude adapter + budget enforcement | **48–68** | **24–36** |
| v2.1 | Public Ticket Conversation + Ticket Assignment; runs on complete v2.0 without v2.2 | 16–24 | 9–14 |
| v2.2 | Admin Portal, account/staff/role/activation management and aggregate dashboard | 12–20 | 7–12 |
| **Total incremental work** | Full target; no stack/3-tier change | **76–112** | **40–62** |

Ranges include engineering review, tests, fixes, docs and contingency. AI-assisted
means an engineer uses an assistant; it is not autonomous runtime or a guarantee.
Assume existing stack/tools and later approved dependency installation. Exclude
waiting for approvals, public deployment, Owner DB import and any Live test.
v2.0 is roughly3–5 focused8-hour days; do not compress security to force a date.

### v2.0 ordered phases

| Phase | Human-only | AI-assisted | Exit criteria |
|---|---:|---:|---|
| 0 — Contract/baseline | 3–4 | 1.5–2 | Approve release-specific API/ERD/RBAC subset; new DB; freeze119+5 regression lane |
| 1 — Auth and ownership | 14–20 | 7–10 | Argon2id, JWT/session/refresh/CSRF/throttle, CUSTOMER registration, first-run ADMIN/STAFF bootstrap, server-side scopes and no legacy bypass; security tests |
| 2 — Customer/shared Staff UI | 10–14 | 5–7 | Customer create/list/detail/status, reused staff workflow/labels/dashboard, role routes/session states; no conversation or assignment dependency |
| 3 — Claude/budget integration | 10–14 | 5–7 | Haiku-only strict adapter, explicit key resolver, timeout/attempt1, persisted grants/reservations/settlement/idempotency; fake transport tests only |
| 4 — Verification/review/handoff | 11–16 | 5.5–10 | Full regression/security/coverage/lint/TS/build/UI; docs sync; up to2 independent review/fix rounds if authorized |
| **Total** | **48–68** | **24–36** | Contingency included within ranges; no hidden security cut |

Phase1 must complete ownership enforcement before an integrated customer portal
is usable. Phase3 fake transport/ledger unit work may overlap Phase1/2 after
contracts stabilize, but final integration and release verification are serial.
Shared Staff UI can start against fake DTOs while backend auth is built. Fixture
authoring/docs can overlap both; final cross-role tests cannot be skipped.

### Later incremental phases

v2.1: design/migration/permission transition (human4–6, assisted2–3), conversation
and assignment backend/UI (8–12 / 4–7), regression/race/UI/review (4–6 / 3–4).
Total16–24 / 9–14 hours. Add assignee/message schema only here, import existing
v2.0 tickets as unassigned, preserve existing ownership/provenance. Until v2.1,
all active STAFF may handle the shared queue; from v2.1, staff mutations require
self-assignment (unassigned is readable/claimable). ADMIN assignment appears in
shared ticket detail, not an unfinished Admin Portal. A minimal authorized
active-staff ID/display-name selector contract can be finalized at this gate.

v2.2: user/role/activation backend and last-admin transaction guard (4–7 / 2–4),
Admin UI/dashboard reuse (4–7 / 2–4), security/regression/review (4–6 / 3–4).
Total12–20 / 7–12 hours. v2.0 role/session enforcement is reused; it must not be
postponed to this account-management release.

## Minimum acceptance criteria by version

| Version | Required evidence before its Owner release gate |
|---|---|
| v2.0 | Register only CUSTOMER; Argon2id password storage; login/logout/refresh/expiry/revocation/CSRF/throttle tests; backend403/404 role+ownership matrix including list totals, detail, CRUD and classify; no auth-free v1 routes mounted; customers create/track own tickets; STAFF manages shared queue and ADMIN uses same shell with explicit permissions; source labels/manual review persist; mock default and0 external requests in CI; Claude strict output/refusal/truncation/timeout fake tests; no key in frontend/logs; approved-grant/budget/concurrency/crash/idempotency tests; full119+5 plus new tests, lint/coverage/TS/build/UI PASS |
| v2.1 | All v2.0 acceptance remains; customer/assigned-staff/admin public threads and spoofing/XSS/length/RESOLVED checks; immutable message authors; claim/reassignment race/version/inactive-assignee tests; wrong staff cannot mutate/classify; existing tickets remain claimable; messages persist/reload; fixture migration/rollback; full regression/UI PASS |
| v2.2 | All earlier acceptance remains; admin-only account/role/staff UI/API; no public privilege grant; last-active-admin race safety; deactivation/role change revoke current sessions immediately; no password hash/credential disclosure; dashboard aggregates correct including zero data; full regression/UI PASS |

Each version is independently deployable from its own source/tag and fresh DB:
v2.1 includes the v2.0 foundation and v2.2 includes both earlier feature sets,
without needing another version running as a separate service. Test fresh startup
and synthetic migration-chain upgrade for each release; real-data upgrades need
separate Owner approval.

No version requires a paid call to prove offline readiness. Claude adapter
implementation can PASS with fake transport while **Live auth/accuracy remain
NOT VERIFIED** pending a separate Owner-approved synthetic request budget.
The API target USD5 requires the budget guard before any paid request; `.env`
values alone never qualify. Keep Mock/Gemini and do not auto-fallback to paid AI.

v2.0 schema subset: users/auth sessions/refresh/throttle, owned tickets/category
with versions and CLAUDE provenance, approval/budget/operation ledger. Defer
assignee/message entities and admin-management routes. The full OpenAPI's first
subset is auth(5), ticket CRUD(5), classify(1), dashboard(1):12 operations; define
Staff/Admin dashboard authorization in that subset. Assignment/thread(3) follow
in v2.1, admin account operations(4) in v2.2; any directory metadata addition
requires that phase's contract review. No future table/router is required to boot.

## Critical path, reuse and security constraints

Critical path: contract approval → auth/session foundation → backend role/owner
policy → customer/staff integration → guarded provider integration → complete
security/regression/UI checks → Owner review. Parallel work reduces elapsed time
only when actual people/capacity exist; summed effort above remains. This task
does not spawn implementation agents or assume unconstrained parallelism.

Reuse existing filtering/sort/pagination, ticket forms/status, charts, toasts,
resource states, string-ID handling,3-tier patterns, Mock/Gemini adapters, SDK
test doubles and offline CI. Avoid generic policy engines, background jobs,
duplicating whole apps or prebuilding future portals. Keep the v1 compatibility
factory/test lane isolated; do not reuse its unauthenticated router in v2.

Highest risks remain IDOR/role escalation, refresh replay/CSRF, key leakage,
shared-key cost, SDK compatibility and SQLite races. Controls/tests in
[security model](v2/SECURITY_MODEL.md) remain mandatory in v2.0. Only assignment
authorization and last-admin management races are deferred with their features;
current-role/active-session enforcement is required from v2.0. Any estimate
overrun cuts noncritical polish, never auth/ownership/key/security test coverage.

Phase 1 needs approval to install a small justified dependency set: proposed
`pwdlib[argon2]`, `PyJWT`, official `anthropic`, and migration tooling (prefer
Alembic for repeatability). Resolve/pin exact versions and transitive licenses
then; do not install now. Reuse existing validation/test tooling. No new frontend
framework, auth service, Redis, NLP framework or separate microservice.

The Claude phase may be developed entirely with fake transports. Any actual Claude test
requires a **separate Owner approval**, exact model/request cap and fresh isolated
synthetic DB/ports. The failed Gemini budget cannot be reused. No production DB
import is implied by a successful fixture rehearsal.

## Definition of Done for each future phase

Requirements/AC mapped to code and tests; controllers only validate/authorize/map
HTTP, services own policies and orchestration, repositories own scoped queries.
No unrelated refactor or secret in browser/log/output. Update PROGRESS/HANDOFF,
test evidence and affected OpenAPI/ERD/UML in each phase. State PASS, FAIL,
BLOCKED and NOT VERIFIED accurately. Fix relevant failures before moving on.

All 119 legacy backend and 5 frontend tests remain green in their frozen v1
compatibility lane. New secured v2 tests are additional; those old tests do not
prove v2 auth. Run new v2 suite, lint, measured coverage, TS, production build
and role-based UI smoke. Require explicit Owner decisions for scope/architecture
changes, installation, data operations and Git/Live actions.

## Release separation

Finish the separately approved v1 release using [v1 packet](V1_FINAL_RELEASE_PACKET.md).
After v1 release and v2 implementation approval, propose an isolated v2 feature branch;
do not create it during this research task. Preserve the v1 tag and tests as a
reference. Never expose auth-free legacy routes inside the secured v2 process.
No v2 schema change or default startup migration may touch the Owner database.

## Current design verification

This task validates documentation links, the proposed OpenAPI and traceability,
checks Git/env tracking metadata and compares the documentation/evidence delta.
The approved v1 release verification reruns offline tests; it does not establish
v2 implementation or Live access. Final recorded
checks and unresolved approval items are in PROGRESS/HANDOFF. Stop at
**V2.0 Implementation Approval Gate**.
