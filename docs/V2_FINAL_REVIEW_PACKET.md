# V2.0 External Review Packet

Date:2026-12-08 (Asia/Bangkok). Status: **READY FOR OWNER GIT APPROVAL** for
external source review; not an external-review PASS, release or Live approval.
**Feature Freeze. Stop at V2.0 Git Approval Gate.** No implementation change,
dependency installation, commit/stage/push/merge/tag/release, Owner DB migration
or Live request was performed during this preparation.

## 1. Exact baseline and snapshot

| Reference | Exact value / interpretation |
|---|---|
| Owner-requested historical v1.0.0 baseline |`8d938195124659a2d8973aa86c96fce7abdf4925` |
| Equivalent current v1.0.0 baseline after approved identity rewrite |`26d650634441e91869551ad0a3845cab8bf63f91` |
| Shared source tree of both baselines |`4917e0e086a53dcd145642c48e2a75d3598abf72` |
| Local branch / HEAD |`feature/v2.0-customer-support` / `26d650634441e91869551ad0a3845cab8bf63f91` |
| Remote main |`26d650634441e91869551ad0a3845cab8bf63f91` |
| Remote existing fix branch |`85ab3bacabc98202a34436449562c3303cd4d5a5` |
| v1.0.0 annotated tag object / peel |`709fb051672dc79ca7388f87026961d8bbb09a0e` / current baseline above |
| Remote v2 branch |Not present; local changes are unpublished |
| Index / worktree |Index empty; intentional uncommitted v2 changes plus excluded Owner template |

Both baseline objects exist locally and their tree hashes are equal. Do not
reset to the historical SHA or undo the approved identity migration. Older
review/test reports intentionally retain historical references; use
[GIT_IDENTITY_MIGRATION.md](GIT_IDENTITY_MIGRATION.md) for exact mapping. There
is no v2 implementation commit SHA yet. The frozen source/test hashes in
[V2_TEST_EVIDENCE.json](V2_TEST_EVIDENCE.json) were rechecked and match; the
preparation snapshot is recorded separately in
[V2_REVIEW_PREPARATION_EVIDENCE.json](V2_REVIEW_PREPARATION_EVIDENCE.json).

Exactly **80 candidate files** are listed in section12 and
[V2_COMMIT_WHITELIST.json](V2_COMMIT_WHITELIST.json). One additional dirty path,
`backend/.env.example`, belongs to Owner and is explicitly excluded. Its contents
were not read/diffed; only original size/mtime were compared. Actual backend/.env
is ignored/untracked and was not opened, loaded, printed, hashed or overwritten.

## 2. Scope, architecture and API

Approved v2.0: register/login/logout, secure sessions/JWT, backend RBAC, Customer
own-ticket portal, reused shared Staff UI, ADMIN role without a separate portal,
Claude Haiku-only adapter and durable budget admission. No Conversation,
Assignment, Admin Portal or general Account Management implementation. The
historical full-upgrade documents are archived backlog; current authority is
[V2_0_SCOPE.md](v2/V2_0_SCOPE.md) and current sections of the design artifacts.

Stack remains React/TypeScript/Vite → FastAPI → SQLAlchemy/SQLite. Controllers
parse/authorize HTTP context, services enforce policy/transactions/provider
orchestration, repositories apply scoped queries/persistence. The separate
`app.v2_main:app` composition root and `V2Base` metadata never mount the auth-free
v1 routes. Existing v1 factory/source/tests/spec remain unchanged; explicit
VITE_APP_VERSION=v1 is an isolated compatibility lane, not an auth bypass in v2.

V2 changes are intentionally a separate versioned API: canonical string signed64
IDs, owner_id/version, authenticated DTOs and paginated envelopes, expected_version
for mutations, Idempotency-Key for classification. V1 contract is unchanged.
Concrete OpenAPI3.0.3 has9 paths/12 operations, tested against runtime routes:

| Operations under /api/v2 | Purpose |
|---|---|
|POST /auth/register, POST /auth/login |Customer-only signup, sign-in |
|POST /auth/refresh, POST /auth/logout, GET /auth/me |Session lifecycle/current identity |
|POST /tickets, GET /tickets |Create own request, scoped list/search/filter/sort/page |
|GET /tickets/{id}, PATCH /tickets/{id}, DELETE /tickets/{id} |Read/versioned policy-controlled mutation |
|POST /tickets/{id}/classify |Explicit classification with version/idempotency gates |
|GET /dashboard/stats |Shared Staff/Admin aggregates |

Traceability: [INVEST/applicability](v2/REQUIREMENTS.md),
[IA/screens/UI](v2/UI_UX.md), [C4/folders/three tiers](v2/ARCHITECTURE.md),
[ERD/migration](v2/DATA_MIGRATION.md), [security](v2/SECURITY_MODEL.md),
[OpenAPI](v2/openapi.yaml), [class/sequence diagrams](v2/UML.md),
[test strategy](v2/TEST_STRATEGY.md). No deferred endpoint/table is shipped merely
because it appears in an archived design section.

## 3. Authentication, hashing and lifecycle

1. Strict registration DTO normalizes email, validates display name and15–128
   character password, rejects role/active/hash/other extra fields. Service sets
   CUSTOMER. Database enforces unique email and allowed roles.
2. Argon2id uses memory19456KiB, time2, parallelism1. Only hash stored; passwords
   are SecretStr in DTOs and never returned. Login uses a dummy hash for unknown
   identity and generic wrong/inactive credentials errors. Persisted throttles
   allow5/account and20/IP per900-second window, separately by action.
3. Login creates a persisted revocable session (max604800s). Access JWT uses
   HS256 only and a separate >=32-byte signing secret; default/max lifetime900s.
   Required typed claims: sub/sid/jti/iss/aud/iat/nbf/exp/type. Canonical positive
   signed64 sub, UUID session/jti, exact issuer/audience/type and bounded time
   claims checked; expiry checked with injected clock, future skew<=30s.
4. Every protected request reloads active user/current role and matching active
   DB session. JWT does not grant a cached role. Logout/session revocation rejects
   even a not-yet-expired access JWT. Write/classify paths reauthorize at critical
   points, including after provider execution.
5. Refresh is an opaque random token stored only as SHA256 digest, in HttpOnly
   cookie scoped to /api/v2/auth; Secure default, SameSite=Lax. Session-bound HMAC
   CSRF cookie/header and exact Origin protect refresh/logout. Login/register also
   require exact Origin. Rotation consumes the previous digest; replay revokes
   the session family. Lifetime is the original session deadline, not unlimited
   sliding extension.
6. Browser access token stays in memory. Reload restores via single-flight refresh.
   GET may refresh/retry once; mutations are never automatically retried. Logout
   revokes the server session, clears matching cookies and local private state,
   and broadcasts clearing to tabs. Request epochs prevent delayed responses
   from a prior account from clearing/retrying/returning data under a new account.

Loopback HTTP may explicitly disable Secure cookies for demo; production requires
TLS/approved settings. Cross-tab simultaneous refresh can fail closed and require
login. Expired session/refresh-digest retention needs future maintenance. No
email verification, password-recovery flow, MFA or public deployment claim.

## 4. RBAC and ownership matrix

| Operation | Anonymous | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|---|
|Register/login |Public with Origin/validation/throttle |Same public entry points |Same |Same |
|Current user |401 |Self |Self |Self |
|Create Ticket |401 |Own; owner from session |403 |403 |
|List/detail |401 |Own scope only; foreign404 |Shared queue |Shared queue |
|Patch status/priority/category |401 |Own403, foreign404 |Shared queue + version |Shared queue + version |
|Patch title/description |401 |Own403, foreign404 |403 |Allowed + version; clears stale AI metadata |
|Classify |401 |Own403, foreign404 |Allowed + version/idempotency; paid gates separate |Same paid gates; role alone grants no spend |
|Delete |401 |Own403, foreign404 |403 |Allowed + version |
|Dashboard |401 |403 |Allowed |Allowed |
|Create STAFF/ADMIN or paid grant over HTTP |Absent |Absent |Absent |Absent |

Repository scope adds owner_id=current actor for CUSTOMER and applies to detail,
collection totals, search/page and mutations. Owner cannot be supplied in create
DTO. Service checks current DB role and scoped existence before write permission;
foreign404 does not reveal whether another Customer's ticket exists. Expected
version/CAS prevents stale writes; signed64 IDs remain strings through UI/API.
Human category/priority changes preserve classification provenance; Admin text
change clears obsolete summary/source/time. No assignment requirement in v2.0.

First-run `app.v2_bootstrap` accepts a NEW .db path only, prompts for distinct
ADMIN/STAFF identities and hidden confirmed passwords; no defaults/password CLI
arguments. Hashes persist, credentials are not printed. Existing files/companions
are refused. It is a local operational setup, not general account management.

IDOR/BOLA and privilege regression evidence (backend/tests/v2):

- `test_customer_ownership_collection_and_detail`: own/foreign list totals/detail,
  shared queue and anonymous401.
- `test_customer_mutations_denied_without_idor`: Customer own403/foreign404 for
  PATCH/DELETE/classify; original ticket unchanged.
- `test_create_rejects_mass_assignment` and registration mass-assignment tests:
  reject owner/status/priority/assignee/source/role injection.
- `test_staff_admin_rbac_and_stale_versions`: role boundaries and409 stale writes.
- `test_expiry_revocation_and_current_db_role`, `test_jwt_adversarial`:
  revoked/expired/tampered token and current-role checks.
- `test_classify_rechecks_after_provider`: edit/delete/deactivation/demotion in
  flight prevents stale persistence. Browser smoke independently checks second
  Customer access denial and role navigation.

## 5. Database initialization, migration and rollback

Nine application tables: users, auth_sessions, refresh_tokens, auth_throttle,
categories, tickets, ai_budget_accounts, live_approval_grants, ai_operations.
V2 uses a separate file/schema, not an in-place extension of Owner v1 data.
Ticket/User AUTOINCREMENT, FK enforcement, uniqueness/check constraints and
owner-created/status-priority indexes are present. Ledger ticket FK becomes null
after delete; financial/operation evidence survives.

Fresh path is reserved with O_EXCL; Alembic revision v2_0001 initializes schema,
categories and bounded app account. Startup only reopens a known exact current
v2 revision; legacy/unknown/other revision refused without upgrade/reset. Safe
synthetic tests prove initial schema/restart/persistence and legacy bytes unchanged
on refusal. Initial migration references current model metadata; later schema
changes require a new reviewed migration, not edits under this revision.

Rollback for local demo: stop only owned test processes; return to v1 code with
its original untouched DB, retaining the separate v2 DB for inspection. No
automatic downgrade (explicitly disabled), drop/reset or destructive migration.
For a future real v2 upgrade, require offline consistent backup (SQLite backup
or stopped-writer file set), tested restore to a separate path and rollback
verification before Owner approval. Legacy ownership/import mapping and Owner
DB migration are **NOT VERIFIED / not performed**; archived import blueprints
are not implemented tooling. No switch of Owner DB/config occurs here.

## 6. Claude adapter and error boundary

Exact model `claude-haiku-5-5` is the only accepted Claude model. Fixed endpoint
https://api.anthropic.com/v1/messages, SDK2.18.0, explicit API key, no credential
discovery in the adapter, retries0 and redirectsFalse. Default timeout30s
(settings validation bounds1–60s), output<=1024, serialized ticket payload<=12000
bytes. The30s setting is an SDK/HTTP timeout, not a verified hard end-to-end
wall-clock deadline. A request hook blocks a second physical send or a different endpoint.
System prompt treats user ticket JSON as untrusted; only title/description sent,
no tools/history/credentials. This is a boundary test, not proof a Live model
resists every prompt injection.

Structured output uses output_config.format JSON schema with category/priority/
summary and additionalProperties=false; local ClassificationResult enforces
allowed labels and nonblank <=300-character summary. Only completed valid output
is persisted; refusal/truncation/invalid output produces safe502. Transport timeout
maps504; HTTP/provider failures map safe502; no raw provider body/key in errors.
Known usage on invalid output is still accounted. Cache-token usage is treated
as unverified and held. Service rechecks role/session/ticket version after the
call; stale output cannot overwrite a changed/deleted ticket, while spend remains.

Official documents rechecked without a provider request: exact model ID is listed
in the [Haiku overview](https://platform.claude.com/docs/en/models/haiku-5-5/overview);
[structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
documents the JSON output configuration. Account/model entitlement and actual
Live schema acceptance remain NOT VERIFIED. Mock is deterministic rules, not
an LLM. Gemini adapter remains unchanged in v1; v2 Gemini paid admission fails
closed pending verified billing support. No fallback to Gemini/Sonnet/Opus.

## 7. Budget Guard and real limits

Units: integer microUSD, 1USD=1,000,000. Per-database app account cap<=5,000,000,
usable4,000,000 leaves nominal headroom; this is not a provider-account-wide cap.
Admission requires runtime approval AND a persisted unexpired/nonrevoked Owner
grant, exact provider/model, verified rate/bound flags, remaining request count,
grant cost capacity and app usable balance. No role, UI toggle or .env budget
number alone grants money. Owner grant creation is local CLI only, never HTTP.

BEGIN IMMEDIATE serializes admission/account updates across concurrent SQLite
connections. Reservation=max(50,000 microUSD, conservative cost at32768 input/
1024 output bound, grant reservation). Reserve increments consumed request count
and reserved balance before dispatch. Predispatch rechecks grant/session/policy;
confirmed predispatch cancellation releases money, but does not restore the
consumed grant request count. No DB transaction remains open during network I/O.

Durable states: RESERVED → DISPATCHED → SETTLED or UNSETTLED; confirmed predispatch
failure → CANCELLED. Timeout/crash/unverifiable usage remains held across restart;
there is no automatic refund/reconciliation/resend. Known token usage settles
money even for invalid/stale output. Usage above bound/reservation or unexpected
debt is recorded and disables new admission rather than clamping away spend.
Unique(actor,idempotency key) plus request fingerprint/version checks prevents
paid duplicate dispatch; stale/pending/changed result returns409/404. Failed
unknown operations are never automatically retried or given a new key/grant by
the app. A separate manually initiated request still faces all admission gates;
the proposed one-request Live grant must reject any second request.

Accounting rate card uses ceil((input_tokens +5*output_tokens)/2) microUSD,
equivalent to conservative$0.50/$2.50 per MTok. The
[official pricing table](https://platform.claude.com/docs/en/about-claude/pricing)
currently distinguishes lower short-prompt and higher long-prompt tiers; code
retains the higher assumptions. Revalidate pricing, billable thinking/cache/
schema overhead and input-token bound before Live. These are estimated costs,
not invoice reconciliation. External requests, other databases/API users, changed
pricing and unverified billable units are outside this app ledger. No guaranteed
$5 vendor invoice ceiling; the implementation does not claim env budget values
enforce a provider cap. Tests prove fake-usage arithmetic/concurrency/failure
behavior, not actual billing.

## 8. Verification and security-critical coverage gaps

Fresh preparation run on frozen source/current local HEAD:

| Check | Actual result |
|---|---|
|Backend |228 PASS in79.44s (JUnit79.416s),0 failures/errors/skips;119 original+109 new |
|Frontend |14 PASS;5 original+9 session/race cases |
|Lint/dependency integrity |Ruff PASS, pip check PASS |
|TypeScript/build |PASS; same index-DAuF7op0.js bundle |
|Backend statements |1614/1694=95.28%;80 missed |
|Backend branches |259/320=80.94%;61 missing arcs |
|Backend combined |1873/2014=93.00%;4 pre-existing excluded lines |
|Unchanged v1 app combined |95.83%, preserved |
|Added v2 app combined |91.73% |
|UI browser evidence |32 groups PASS carried from identical source;16 v2+16 legacy,0 JS exceptions/Live calls; not rerun in preparation |
|Independent review |Previously completed one reviewer/two rounds; Round2 PASS; no third round performed |

Coverage scope: backend/app only; scripts/migrations/frontend/provider internals
excluded from measurement scope, not represented as tested100%. Browser smoke
does not contribute to pytest coverage. Exact missing lines/arcs remain in the
original and preparation JSON evidence. Key review targets:

| File under backend/app | Combined % | Security-relevant untested lines / arcs |
|---|---:|---|
|security/auth.py |87.18 |38–39 corrupt hash exception;59 oversized JWT;68 noncanonical UUID;90–92 malformed/incorrect CSRF; arcs58→59,67→68,89→90 |
|security/http.py |90.00 |26 disconnect;43 repeated replay receive; chunk continuation31→23 |
|services/v2/auth.py |86.78 |36 register throttle;71 login recheck race;81 short/absent refresh;88 expired/missing/revoked refresh;95–96 inactive refresh;106 short logout; missing token/session exit arcs |
|services/v2/budget.py |89.78 |43 pending replay;54 duplicate reserve;79/88 wrong state;104–105 invalid token usage;110 duplicate settlement; unknown no-op exit |
|services/ai/claude.py |80.00 |34 oversized payload;41 second/different-send guard;46 invalid key;63 AppError propagation;71 cache usage;82–85 standalone wrapper |
|services/v2/tickets.py |92.40 |82 role recheck denial;99 stale entry;116 direct Mock branch (UI-covered);121/124 exception branches;131–132 schema-validation failure |
|v2_config.py |80.85 |28 malformed origin;34 lifetime bounds;36 bad mode;38 provider bound;43 lazy production key resolver (deliberately not resolved) |
|v2_database.py |84.00 |17 invalid SQLite URL;20 absent parent;33 companion file;48 other-revision refusal |
|repositories/v2_tickets.py |85.00 |35/37/39 optional status/priority/category;63 missing category;70/76 repository CAS fallback |

Controllers/auth dependency and auth/budget repositories reach100% in this run,
but that does not imply all combinations/races/security attacks are covered.
No additional tests or implementation fixes are added under Feature Freeze.

### Two P2 findings and regression evidence

| Finding | Fix already reviewed | Regression / verdict |
|---|---|---|
|V2-R1 delayed401/200 from account A clears/retries/returns data after login B |AuthSession epoch fences before dispatch/refresh/retry/clear/return |frontend/tests/authSession.test.mjs: old POST401, GET401, GET200 races; all PASS; Round2 PASS |
|V2-R2 rejected IP still allocates a row per unique email |IP bucket checked before account allocation; early stop |test_ip_rejection_does_not_allocate_unique_account_buckets:120 attempts,20 normal failures+100 throttled,21 rows; PASS; Round2 PASS |

[Independent review](V2_INDEPENDENT_REVIEW.md) preserves Round1 FAIL and fixes;
there is no claim the initial implementation had no findings. Review was local,
not a completed external GitHub review. UI evidence includes Customer BOLA,
all3 roles, mobile360, EN/VI Mock/human review, KPI/delete, API/SQLite/UI/session
persistence after backend restart and owned-test-process cleanup. Synthetic
[screenshots](screenshots/v2-customer-tickets.png) contain no real customer data.

## 9. Security/dependency and candidate hygiene

Fresh OSV query covers69 pinned backend runtime/dev packages:0 known advisories.
Fresh npm audit:0 vulnerabilities. pip check PASS. No dependency installed or
pin changed in this preparation. Results are point-in-time known-advisory checks,
not proof of no unknown issue. Requirements-dev reuses the v2 lock, which includes
the original v1 lock plus10 approved pins; no frontend dependency addition.

Known-pattern scans PASS for80 candidates,177 safe Git-visible files and152
reachable history blobs; no findings. Details are documented in preparation
evidence. Owner-modified template is excluded before any content
read; private env ignored/untracked. No databases, browser profiles, cookies,
logs, virtualenv/node_modules/dist, raw HTTP captures, bundles or ignored artifacts
are in the whitelist. New backend/v2.env.example is a blank safe template.
The four PNGs are unchanged inspected synthetic UI captures. Scans cover known
formats/credential paths, not arbitrary encodings or every possible secret.
Future staged diff must be rechecked; a clean scan now is not approval to add files.

## 10. PASS / FAIL / NOT VERIFIED and residuals

**PASS:** baseline identity/tree mapping; frozen source hash consistency; approved
v2.0 scope; authenticated routes/ownership/RBAC/bootstrap; offline Claude schema/
failure handling and persisted budget tests;228+14 fresh tests/lint/build; carried
32-group UI evidence; two P2 fixes/review Round2; dependency/hygiene checks.

**FAIL:** no unresolved confirmed blocking implementation failure in verified
offline scope. Historical v1 Gemini Live E2E HTTP504 remains accepted FAIL and
is not retested/relabelled. A feature-branch push alone does not trigger existing
CI: publication plan must dispatch it or use an explicitly approved PR.

**NOT VERIFIED:** external v2 review, published v2 exact HEAD/hosted CI, fresh
installation elsewhere, Claude real authentication/account entitlement/output/
latency/accuracy/invoice/bounds, Owner DB import/migration, production TLS/
deployment, formal penetration/load/WCAG audits. Prior hosted PASS at26d6506 and
85ab3ba is v1 source only. Local228-test evidence is not hosted-v2 evidence.

Residual risks: fail-closed cross-tab refresh can require login; expired session/
refresh-digest retention needs maintenance; single-node SQLite has no high-write
SLA; distributed abuse controls and credential recovery/MFA/email verification
are outside this portfolio scope. Budget assumptions require review before Live.
Code was not changed to close untested branches under this preparation task.

## 11. Claude Live preparation — one request, not execution

[CLAUDE_LIVE_VERIFICATION_PLAN.md](CLAUDE_LIVE_VERIFICATION_PLAN.md) proposes
exactly1 synthetic request using existing Owner configuration, no key reentry,
no retry or fallback. Separate explicit approval is still required. New isolated
DB/free ports, one persisted Owner grant (request_limit1), finite expiry, verified
price/bounds and reservation must pass before backend runtime privately resolves
the existing key. Do not load/read/copy/print .env during this preparation.
Prepare safe token-usage/estimated-cost evidence only; unknown billing stays held
and stops the test. A synthetic response cannot prove general model accuracy.

## 12. Exact whitelist and proposed publication

Machine-readable authoritative paths:
[V2_COMMIT_WHITELIST.json](V2_COMMIT_WHITELIST.json). The grouped inventory below
must match it exactly, including this packet and both JSON records. No glob or
`git add .`; no backend/.env.example. These are proposals, not staged commits.

<!-- INVENTORY_START -->
### Proposed commit1 — feat(backend): add v2 auth ownership and guarded Claude classification (36 files)

- `backend/app/controllers/v2_auth.py`
- `backend/app/controllers/v2_dependencies.py`
- `backend/app/controllers/v2_tickets.py`
- `backend/app/models/v2_entities.py`
- `backend/app/repositories/v2_auth.py`
- `backend/app/repositories/v2_budget.py`
- `backend/app/repositories/v2_tickets.py`
- `backend/app/schemas/v2.py`
- `backend/app/security/__init__.py`
- `backend/app/security/auth.py`
- `backend/app/security/http.py`
- `backend/app/services/ai/claude.py`
- `backend/app/services/v2/__init__.py`
- `backend/app/services/v2/auth.py`
- `backend/app/services/v2/bootstrap.py`
- `backend/app/services/v2/budget.py`
- `backend/app/services/v2/tickets.py`
- `backend/app/v2_bootstrap.py`
- `backend/app/v2_config.py`
- `backend/app/v2_database.py`
- `backend/app/v2_grant.py`
- `backend/app/v2_main.py`
- `backend/migrations/v2/env.py`
- `backend/migrations/v2/versions/0001_initial.py`
- `backend/requirements-dev.txt`
- `backend/requirements-v2.lock.txt`
- `backend/tests/v2/__init__.py`
- `backend/tests/v2/conftest.py`
- `backend/tests/v2/test_auth.py`
- `backend/tests/v2/test_budget.py`
- `backend/tests/v2/test_claude.py`
- `backend/tests/v2/test_cli.py`
- `backend/tests/v2/test_database.py`
- `backend/tests/v2/test_tickets.py`
- `backend/v2.env.example`
- `docs/v2/openapi.yaml`

### Proposed commit2 — feat(frontend): add customer portal and role-based support workspace (17 files)

- `frontend/src/App.tsx`
- `frontend/src/V2App.tsx`
- `frontend/src/components/layout/Layout.tsx`
- `frontend/src/components/tickets/TicketForm.tsx`
- `frontend/src/features/auth/AuthContext.tsx`
- `frontend/src/features/auth/AuthPage.tsx`
- `frontend/src/pages/DashboardPage.tsx`
- `frontend/src/pages/TicketDetailPage.tsx`
- `frontend/src/pages/TicketListPage.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/services/authSession.ts`
- `frontend/src/services/session.ts`
- `frontend/src/styles/app.css`
- `frontend/src/types/ticket.ts`
- `frontend/src/vite-env.d.ts`
- `frontend/tests/authSession.test.mjs`
- `frontend/vite.config.ts`

### Proposed commit3 — docs: prepare v2 external review design and verification packet (27 files)

- `README.md`
- `docs/CLAUDE_LIVE_VERIFICATION_PLAN.md`
- `docs/GIT_IDENTITY_MIGRATION.md`
- `docs/HANDOFF.md`
- `docs/PROGRESS.md`
- `docs/TEST_REPORT.md`
- `docs/V2_COMMIT_WHITELIST.json`
- `docs/V2_FEASIBILITY_REPORT.md`
- `docs/V2_FINAL_REVIEW_PACKET.md`
- `docs/V2_IMPLEMENTATION_PLAN.md`
- `docs/V2_IMPLEMENTATION_REPORT.md`
- `docs/V2_INDEPENDENT_REVIEW.md`
- `docs/V2_REVIEW_PREPARATION_EVIDENCE.json`
- `docs/V2_SECURITY_AUDIT.md`
- `docs/V2_TEST_EVIDENCE.json`
- `docs/screenshots/v2-customer-tickets-mobile.png`
- `docs/screenshots/v2-customer-tickets.png`
- `docs/screenshots/v2-staff-dashboard.png`
- `docs/screenshots/v2-ticket-review.png`
- `docs/v2/ARCHITECTURE.md`
- `docs/v2/DATA_MIGRATION.md`
- `docs/v2/REQUIREMENTS.md`
- `docs/v2/SECURITY_MODEL.md`
- `docs/v2/TEST_STRATEGY.md`
- `docs/v2/UI_UX.md`
- `docs/v2/UML.md`
- `docs/v2/V2_0_SCOPE.md`

<!-- INVENTORY_END -->

All3 commits must use name ngotuna23a and confirmed email
235090213+ngotuna23a@users.noreply.github.com. Commit1 includes canonical v2 YAML
because runtime/tests depend on it. No new app changes are part of this plan.
The identity-migration document is traceability for the already-approved baseline
rewrite, not an added v2 product feature. The actual workflow file is unchanged
and is not included in the whitelist.

After explicit Owner Git approval only:

1. Recheck source hashes/whitelist, excluded Owner metadata, empty index, branch,
   exact baseline and remote v2 absence/drift. Review only safe paths. Stop on an
   unexpected path/source change or any secret finding.
2. Stage explicit per-group paths, inspect cached name list and complete staged
   diff, run a staged secret check, verify each group matches the approved list,
   then commit. Never stage Owner template/private/runtime artifacts. Re-run
   relevant validation if staged content differs from the reviewed snapshot.
3. Publish only feature/v2.0-customer-support with a normal push and upstream;
   no main merge, force push, tag or release. If branch now exists unexpectedly,
   stop for reconciliation. Record exact3 commit SHAs and final remote/local HEAD.
4. Existing ci.yml push filter is main/fix/**, so explicitly dispatch its existing
   workflow on the feature ref after separately approved publication/CI authority.
   A PR is an alternative only if approved. No workflow edit is made here.
5. Verify backend/frontend jobs PASS at the exact final feature SHA. CI remains
   NOT VERIFIED until then; do not substitute v1 success. Provide immutable GitHub
   links to this packet/evidence/commit range for external independent review.

CI security inspection: contents:read, pinned action SHAs, persist-credentials:false,
no secrets.* reference, no environment/private-env loader, Mock mode, blank Gemini
key, tests with fake Claude transports and explicit --provider mock evaluation.
No Claude Live runner/grant step. V2 runtime defaults Live approval=false and lazy
key resolution; tests override synthetic grants/providers only. GitHub secrets
are not implicitly passed to a job. No actual key is required; never add one to
CI vars. This verifies workflow intent/source, not a hosted run of the new tree.

Until Owner approval: index stays empty, all implementation remains uncommitted,
Owner template preserved, no publication or Live operation. Current gate:
**V2.0 Git Approval Gate**.
