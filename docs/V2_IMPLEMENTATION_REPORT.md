# V2.0 Local Implementation Report

Date:2026-12-08 (Asia/Bangkok). Decision: **GO WITH CONDITIONS for Owner review**.
Stop: **V2.0 Final Implementation Review Gate**. This is an offline local
implementation, not a release or a production-readiness claim.

## Baseline and preservation

- Branch `feature/v2.0-customer-support`, HEAD/baseline
  `8d938195124659a2d8973aa86c96fce7abdf4925`; index empty, no new commit/push.
- Before implementation:119 backend tests PASS (7.77s),5 frontend tests,
  TypeScript/build PASS. All original backend application/tests, frontend ID
  tests and both frozen evaluation datasets remain byte-identical. V1 OpenAPI
  Git content is unchanged; existing checkout CRLF differs from Git LF only.
- Existing12 local documentation files backed up in ignored session artifacts;
  prior plans retained in archived sections. Owner-modified `backend/.env.example`
  excluded and its size/mtime preserved; contents never inspected. Actual
  `backend/.env` ignored/untracked and never read/rewritten by this work.
- Only new synthetic databases used. No Owner DB migration/import, server stop,
  real provider-key lookup or Live request. Branch creation was the only Git
  mutation; no index/history/publication operation occurred.

## Ordered delivery

| Phase | Result / concrete evidence |
|---|---|
| Research/baseline | PASS; released baseline verified; official auth/Claude SDK/schema references checked;119+5 regression baseline captured |
| Design | PASS; approved v2.0 narrowed to9 paths/12 secured operations; INVEST applicability, IA/C4/ERD/UML/security/OpenAPI synchronized |
| Implementation | PASS within v2.0 subset described below; v1 compatibility lane retained separately |
| Testing | PASS;228 backend,14 frontend, Ruff/pip check/TypeScript/build, measured coverage and both browser lanes |
| Independent Review | Round1 FAIL: two confirmed P2 findings; Round2 PASS after fixes/regressions; one reviewer, two rounds total |
| Fix/handoff | PASS; stale-account request fencing and bounded throttle allocation fixed; final tests/audit/docs completed |

## Delivered behavior

Authentication: strict CUSTOMER-only signup, normalized email, Argon2id password
hashes, short HS256 access JWT and database session/current-role checks. Opaque
refresh tokens stored as digests rotate; replay revokes the session family.
Logout revokes server state and clears cookies. Origin/session-bound CSRF,
persisted account/IP throttles, bounded JSON bodies and safe error envelopes.
No default/hardcoded privileged account. New-DB-only prompted CLI creates initial
ADMIN/STAFF; no general account-management endpoint.

CUSTOMER creates and tracks only own requests with scoped search/filter/sort/
pagination/detail/status. Foreign ticket operations return404; own disallowed
mutations403. STAFF uses the existing shared queue, workflow, classification,
human label review and dashboard. ADMIN uses the same UI and additionally edits
request text/deletes with confirmation. Backend enforces every policy; UI hiding
is not the authorization boundary. Canonical string signed64 IDs and optimistic
versions prevent precision loss/stale writes. New v2 IDs are not reused.

Frontend access tokens stay in memory; single-flight refresh, no mutation retry,
protected role routes, sign-in/register/session restore, responsive states and
toasts reuse existing ticket components. Epoch fencing rejects delayed responses
from a prior identity. Actual browser restart persistence and mobile360 checked.

ClaudeClassifier accepts only `claude-haiku-5-5`, fixed HTTPS endpoint, strict
structured fields/local validation, bounded timeout/output, SDK retries0 and a
one-physical-send guard. All provider tests use fake credentials/transports.
Mock stays default and independent. Legacy Gemini adapter is unchanged; v2
Gemini paid admission fails closed pending billing verification. No paid fallback.

Budget Guard persists grants, reservations, request counts, idempotency and
settlement. Atomic admission caps app-account target at$5 ($4 usable); unknown
billing remains held across restart, and unexpected usage/debt disables new
admissions. A static conservative rate card is not proof of current pricing or
a vendor invoice ceiling; future Live approval must verify bounds/rates first.

Separate `app.v2_main:app` composition root and V2Base metadata retain React/
TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and Controller → Service → Repository
three-tier boundaries. Only fresh v2 files are initialized with Alembic revision
`v2_0001`; known current schema can reopen. Legacy/unknown files are refused,
never upgraded automatically. Existing v1 factory/routes are never mounted in v2.

## Verification

| Check | Final actual result |
|---|---|
| Backend combined |228 PASS,0 failures/errors/skips,80.143s;119 original +109 new |
| Frontend |14 PASS:5 original +9 session/race cases |
| Coverage, app only |1614/1694 statements95.28%;259/320 branches80.94%;1873/2014 combined93.00% |
| Ruff / dependencies / frontend |Ruff PASS; pip check PASS; TypeScript/build PASS |
| UI Chrome |16 v2 +16 legacy groups PASS,0 JS exceptions; synthetic DBs/Mock only |
| Provider-boundary tests |Fake transport only; no actual key lookup or Live request |
| API/design consistency |OpenAPI3.0.3 runtime/canonical equality PASS,9 paths/12 operations; future routes absent |
| Secret/dependency review |Known-pattern current-tree/history scan PASS; OSV69 packages0 advisories; npm audit0 vulnerabilities |
| Review |Round2 PASS; independently228 backend49.39s +14 frontend PASS |

Commands and complete per-file missed lines/branches:
[V2_TEST_EVIDENCE.json](V2_TEST_EVIDENCE.json). Coverage measures backend `app`
only; migrations, scripts, frontend and actual provider internals are not included.
Browser smoke is separate from instrumented coverage. No100% coverage claim.

Legacy app subset remains95.83% combined (528/547 statements,69/76 branches),
matching the baseline. Added v2 app subset is91.73% combined (1086/1147 statements,
190/244 branches). The overall93.00% includes both subsets; it is not presented
as the historical v1-only95.83% measurement.

## Status and residual limits

**PASS:** approved offline scope, backend RBAC/ownership, no legacy bypass,
credential handling gates, new-DB safety, regression/testing/build/UI and final
local independent review. Two Round1 FAIL findings are resolved with regressions;
there is no known unresolved blocking FAIL within the verified scope.

**NOT VERIFIED:** real Claude authentication/model availability/structured-output
service acceptance/accuracy/billing, hosted CI for this unpublished v2 tree,
fresh dependency installation on another machine, production TLS/deployment,
formal penetration/load/accessibility audits, and Owner DB legacy import.
Historical v1 Gemini E2E FAIL HTTP504 remains accepted; no retry or changed claim.

Residuals: cross-tab refresh can fail closed and require signing in again;
expired session/refresh digest retention needs future maintenance. SQLite is for
a single-node portfolio MVP, not high-write/SLA guarantees. No email verification,
password recovery/MFA or public-deployment approval. Conservative app budget
does not guarantee vendor charges. Conversation/Assignment remain v2.1; Admin
Portal/general Account Management remain v2.2. No such schema/routes/UI shipped.

Owner may review the local checkout using README Mock Quickstart and the safe
synthetic screenshots. Future Git delivery and Claude Live verification each
need separate explicit approval; [Live plan](CLAUDE_LIVE_VERIFICATION_PLAN.md)
is prepared but has not been executed.
