# Hosted UI verification update - 2026-12-10

Seven current screenshots and8 focused read-only Customer/Staff checks PASS through
existing headless Chrome/CDP, despite the native Windows browser-tool blocker.
Login, ticket/conversation views, Dashboard reload, Staff Admin-route denial and
logout verified;390px Customer view has no document overflow. Saved Mock results
were viewed without classification or data writes. ADMIN, mutation workflows,
full accessibility and production readiness were not reverified. Older statements
below describe their dated implementation/release checkpoints.
[Current screenshots](../screenshots/README.md) | [Test summary](../TEST_REPORT.md).

---

# V2.2 verification overlay

Retain314 backend and36 frontend baseline case IDs. Add focused ADMIN-only,
strict creation/patch/canonical-ID/filter validation, sensitive-response exclusion,
Argon2id/duplicate-email/no-automatic-session, safe-version/no-op/stale conflict,
last-admin concurrent demotion/deactivation and same-target concurrent CAS tests.
Verify effective role/active changes revoke every access/refresh session,
reactivation cannot restore them, self changes require explicit login, and
injected post-update failure rolls back user and sessions together. Assignment
history/restart and eligibility tests preserve tickets/messages and existing
v2.1 migration/ledger regressions. UI tests use actual JSX escaping/disabled
controls and fake account transports; browser interaction is NOT VERIFIED.
No dependency, Owner DB/config, paid provider or Git publication operation.
Final counts/coverage/review findings: V2_2_REVIEW_REPORT / V2_2_TEST_EVIDENCE.

---
## Historical version design

# V2.1 verification overlay

Retain all265 backend/29 frontend baseline case IDs. Legacy staff-workflow/budget
fixtures explicitly start assigned under the tightened policy; new v2.1 tests
use real unassigned creation/claim endpoints. Old schema/contract assertions now
expect0002 and16 API operations (including PUT), not removed cases.

New coverage: foreign-owner message/assignment404, own customer403, active-target
validation, claim theft/clear/spoof denial, concurrent claim and reply-vs-resolve,
version exhaustion/rollback, strict DTOs/cursors, message pagination/plain text/
authorship/cascade/restart, paid dispatch/result reassignment and ledger behavior.
Migration tests use frozen0001 SQL, preserve every preexisting table/sequence,
verify usable existing signed session, refusal/no automatic upgrade, invalid FK
and injected post-DDL failure byte-for-byte rollback, CLI flag/path safety.
Frontend tests retain29 and add7 role/precision/actual JSX escaping/list tests
using already-pinned Vite/React tooling, no new dependencies or env loading.

Final counts/coverage and two-round independent review evidence are recorded in
V2_1_REVIEW_REPORT.md. Browser smoke and Live remain NOT VERIFIED; no fix to the
sandbox belongs to this scope. No Owner DB, real keys or hosted Git/CI operation.

---
## Historical test strategy

# v2.0 executed verification scope

R3/R4 remediation checkpoint:258 backend/29 frontend tests PASS, preserving the
reviewed228/14 cases. New tests cover per-tab refresh/reload identity continuity,
pending bootstrap pinning, delayed login/logout/cookie races, explicit-login
barrier, lazy primary/legacy key conflicts, no SDK discovery, second-send/host/
method denial, invalid keys and cache-usage reservation retention. Fresh UI23 v2
groups (16 prior+7 cross-tab/reload) plus16 legacy PASS. Exact current coverage
and two-round remediation review evidence live in
[V2_EXTERNAL_REMEDIATION_REPORT.md](../V2_EXTERNAL_REMEDIATION_REPORT.md).
Measurements below retain the earlier implementation snapshot context.

Released baseline8d938195124659a2d8973aa86c96fce7abdf4925;119 original backend and
5 frontend tests unchanged. tests/v2 is a distinct namespace after fixing an
initial pytest basename collision, not weakening legacy tests.

New tests cover passwords/JWT typed claims, expiry/revocation/replay/CSRF/Origin/
throttle, role/owner matrix/list counts, all9 status pairs, signed64/nonreuse,
stale classification and privilege changes in flight, Claude structured/refusal/
timeout/status/no redirect fake transport, budget atomicity/idempotency/uncertain
restart/debt/pre-dispatch cancel, CLI setup/refusal and concrete runtime/canonical
12-operation equality. JSON body-size/media-type guards have regressions.

Frontend retains5 ID cases and adds in-memory session/single-flight refresh/no
mutation retry/stale refresh plus3 account-epoch races (POST401/GET401/GET200).
Actual browser smoke covers3 roles, Customer BOLA, mobile360, EN/VI Mock, human
review, KPI changes, delete confirmation and API/SQLite/UI/session persistence
after actual backend restart. Legacy16-group smoke remains a separate v1 lane.
All test DBs/profiles/ports new; owned processes stop; provider-key lookup blocked.

Final counts, statement/branch coverage and missed lines are recorded in current
implementation/test evidence, not inferred from baseline95.83%. Two read-only
review rounds maximum; findings need fixes/regressions and final reviewer result.
Hosted v2 CI, real Claude auth/quality/cost and production security are NOT VERIFIED.

---
## Archived full-upgrade test backlog — v2.1/v2.2 cases deferred

# v2 Testing and Regression Strategy

Design only. No v2 implementation exists and no new Live request is authorized.

## Baseline and test lanes

Freeze reviewed SHA `735e3cf59a9c93a77e0f94984d969ed7a4bab204`. Recorded results:
119 backend + 5 frontend PASS, combined backend coverage95.83%; preserve tests,
fixtures and both original24-case evaluation datasets. Do not weaken old tests
to accommodate v2 or re-label them as proof of auth. Existing v1 exact-OpenAPI
checks still target v1, while new v2 checks target its separate canonical spec.

1. Legacy regression: original factory/ORM/DB and119 unchanged tests; original
   five frontend tests remain. Auth-free legacy endpoint fixtures never share a
   DB/process with v2 or appear on its URL space.
2. v2 unit: password/JWT validation, policies/scopes, DTOs, transition/assignment,
   refresh/token accounting, cost arithmetic/rounding/state machine, classifier
   error mapping. Use fake clocks and deterministic transports, no network.
3. v2 API+SQLite integration: real isolated temp-file DB per test, migrations,
   auth cookie headers/Origin/CSRF, scoped CRUD/messages/users/dashboard and
   ledger transactions. Include real concurrent connections for races.
4. Frontend: retain existing tests, add session single-flight/logout, role routes,
   guarded controls, string ID round trips,409/401/504 handling and no duplicate
   mutation. Full typecheck/build; role-based actual browser smoke with Mock.
5. Migration rehearsal: synthetic legacy DB fixtures only, counts/field digests,
   deleted high-water IDs, FK/integrity and rollback. Never use Owner DB.

## Required security/adversarial matrix

| Area | Required cases |
|---|---|
| Authentication | Wrong/inactive credentials; password limits; JWT tamper/none/wrong alg/issuer/audience/type/expiry; session revoke; current DB role |
| Refresh / browser | Rotating replay revokes family; expiry; concurrent refresh; exact Origin; absent/bad CSRF; matching cookie clear; no token storage/log leakage |
| Authorization | Every endpoint × anonymous/CUSTOMER own/CUSTOMER foreign/STAFF unassigned/self/other/ADMIN; collection counts and child IDs do not leak |
| Assignment / admin | Concurrent claims; last-admin demotion/deactivation race; inactive/non-staff assignee; mass assignment; admin cannot mint paid grants via HTTP |
| Tickets/messages | All9 status pairs authorized; version conflicts; resolved reply409; author spoofing422; XSS text; max lengths; literal wildcard/injection search; pagination stable |
| Identifiers / DB | String IDs through signed64 maximum; noncanonical/overflow invalid; new v2 IDs never reused; FK checks; ledger survives ticket deletion |
| Claude adapter | Exact Haiku ID only; strict schema/enums/length; refusals/truncation/empty;429/5xx/timeout; one physical SDK attempt; no redirects, extra provider or paid fallback |
| Budget | No grant/expiry/revocation; missing pricing/bound; concurrent admission; repeated key/payload mismatch; predispatch cancel; crash after dispatch; uncertain spend held; debt disables further calls |
| AI race / privacy | Edit/delete/assignment/session change in flight; no stale write; spend retained; only minimal ticket text sent; no secrets/tools/history in prompt |
| Dashboard | All status counts, high priority, resolution rate at zero/mixed data; cache invalidation after mutations |

Test live modes with fake provider transport; prohibit outbound sockets in automated
suites where practical. A successful fake response proves adapter behavior, not
Claude authentication or accuracy. Live/evaluation requires a future separate
Owner-approved synthetic run with explicit request count and spend cap.

## Quality/evaluation and exit evidence

- Report Category, Priority and Joint accuracy with raw correct/total counts and
  wrong-case IDs; preserve known baseline/holdout metrics and honest limitations.
  New v2 quality cases must be frozen before any algorithm change. No algorithm
  work is authorized by this design task.
- Run full legacy+v2 backend tests, frontend tests, Ruff, measured statement and
  branch coverage, TypeScript and build. Proposed v2 coverage floor80% combined,
  with critical auth/budget branches explicitly tested; percentage alone is not
  security evidence. Record excluded/missed lines and partial branches honestly.
- UI smoke: customer signup/login/create/own scope/reply/logout/reload; staff
  claim/reply/classifyMock/manual edit/status; admin account/assignment/dashboard;
  mobile/keyboard/error/empty/loading; no paid requests.
- CI remains offline/least privilege with pinned actions/locked dependencies.
  Extend existing workflow lanes later; no key, grant, Owner DB or paid endpoint.
- At most two authorized Independent Review & Fix rounds at final implementation;
  review exact diff/test evidence and prioritize security correctness. Current
  task performs a documentation consistency check, not an independent agent review.

Statuses: PASS requires actual evidence; FAIL an observed failed criterion;
BLOCKED an identified dependency/approval preventing execution; NOT VERIFIED an
unexecuted claim. v2 auth/CRUD/budget/Live and performance are NOT VERIFIED until
implemented/tested. Retain v1 Gemini E2E FAIL and its spent request limit.
