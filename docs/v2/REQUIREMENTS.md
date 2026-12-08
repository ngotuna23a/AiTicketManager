# V2.2 accepted requirements overlay

ADM-01 is now implemented (final core scope): ADMIN-only account list/search/
role-active filters/pagination, create STAFF with explicit password, strict
versioned role/state changes, concurrency-safe last-active-ADMIN preservation and
all-session revocation on effective change. No-op does not revoke/increment;
reactivation never restores revoked sessions. No schema/dependency change,
hard-delete/default password/password reset. ADM-02 reuses existing dashboard;
Ticket screens and ADM-03 deletion behavior remain. All prior AUTH/CUS/STF/AI/BUD
requirements and regression cases retained. No future functional version proposed.

INVEST: ADM-01 is split into small independently testable list, create, role/state,
last-admin and revocation stories; each delivers bounded ADMIN workflow value
using existing auth/schema. Acceptance: non-admin403/unauthenticated401; invalid
DTO422; duplicate409; stale409; last-admin409 under race; immediate old access/
refresh401; only explicit new login restores reactivated access; history unchanged.
Evidence maps directly to tests/v2/test_accounts.py and frontend/accounts.test.mjs.

---
## Historical requirements and accepted core stories

# V2.1 implemented INVEST acceptance overlay -2026-12-08

Owner approval activates only Conversation and Assignment. All existing auth,
ownership, safe-ID, version and budget controls remain required. No v2.2 UI/API.

| Story | Independent acceptance / verification |
|---|---|
| CUS-03 | CUSTOMER appends trimmed1-4000 plain-text characters only on own non-resolved ticket, immutable sender/date; foreign404, spoof422, stale409; paginated GET thread |
| STF-02 | Active STAFF atomically claims unassigned to self; concurrent same-version claims yield one200/one409; cannot steal/clear/assign others |
| STF-03/04 | Only assigned STAFF or ADMIN changes workflow/classifies/replies; shared read/dashboard unchanged; AI checks again before dispatch/after result |
| ADM assignment | ADMIN assigns/reassigns/unassigns only active STAFF with expected_version; id/display_name-only active lookup, no account CRUD |
| Conversation lifecycle | Append and ticket version increment commit together; resolved409; no message edit/delete routes; existing ADMIN ticket deletion cascades thread |
| Migration | Fresh0002 plus explicit synthetic0001 upgrade preserves users/tickets/sessions/ledger/sequences; failure rolls back DDL/data/revision; startup refuses old schema |

REST additions only: GET/POST ticket messages, PUT assignment, GET assignable
STAFF; ticket list assignment=all|mine|unassigned and nullable assignee read fields.
The v2.0 requirements below remain historical where explicitly superseded here.

---
## Historical v2.0 scope and full-upgrade blueprint

# v2.0 requirements implementation mapping

Current authority:[V2_0_SCOPE.md](V2_0_SCOPE.md), approved staged plan. The original
INVEST table below is retained as full-upgrade backlog; release applicability:

| Original ID | v2.0 applicability / concrete behavior |
|---|---|
| AUTH-01..04 | Implemented register/login/logout/refresh; Argon2id/JWT/current DB role/session; Customer ownership/BOLA and role tests |
| CUS-01..02 | Implemented own create/list/search/filter/page/detail/status; owner chosen by session, no auto AI |
| CUS-03 | DEFERRED v2.1; no message schema/route/UI |
| STF-01 | Implemented shared queue filters/sort/page; assignment filter DEFERRED |
| STF-02 | DEFERRED v2.1; no assignment schema/route/UI |
| STF-03..04 | Implemented shared STAFF workflow/human labels, expected_version CAS; text ADMIN-only; assignment/reply clauses DEFERRED |
| ADM-01 | DEFERRED v2.2; initial ADMIN/STAFF only through new-DB bootstrap; no public/general account management |
| ADM-02 | Current KPI behavior reused for STAFF/ADMIN; dedicated Admin Portal DEFERRED v2.2 |
| ADM-03 | Implemented admin-only versioned delete/confirmation; ledger survives, new IDs do not reuse; no messages to cascade |
| AI-01..03 / BUD-01 | Implemented Mock + Haiku adapter, schema/timeout/request/idempotency/cost guards and fake-transport tests; actual Live NOT VERIFIED |
| NFR-01 | Implemented accessible labels/states/keyboard basics/mobile360; no formal WCAG certification |
| NFR-02 | New v2 migration/reopen/refuse unknown DB; Owner/legacy import DEFERRED and never performed |
| NFR-03 | Frozen119 backend/5 frontend retained, additional suites/lint/build/UI evidence; no new hosted CI before Git approval |

Current status transitions preserve all9 status pairs. CUSTOMER cannot edit own
workflow, and all foreign operations404; STAFF manages the shared queue, ADMIN
may also edit text/delete. There is no requirement to add assignment now. Each
release remains independently runnable from fresh DB; later upgrades need their
own reviewed migration/contract. Detailed executed status belongs to the final
implementation/test reports, not to the archived design estimates below.

---
## Archived full-upgrade INVEST backlog

# v2 INVEST Requirements and Acceptance Criteria

Status: proposed design, not implemented. See [plan](../V2_IMPLEMENTATION_PLAN.md).
Actors: anonymous, CUSTOMER, STAFF, ADMIN. Owner is an operational approver,
not an automatically equivalent application role. One support organization.

Each row is an independently testable vertical story with negotiable UI detail,
user value, bounded scope and estimated size S (up to one day) / M (up to two).
Dependencies are explicit rather than pretending authentication is optional.
All acceptance cases also require no secrets/credentials in DTOs or logs.

| ID / size / dependency | User story and value | Acceptance criteria (Given / When / Then) | Verification |
|---|---|---|---|
| AUTH-01 / S / none | Visitor registers as Customer | Given a unique normalized email and 15–128-character password, POST register creates active CUSTOMER; role/password_hash/session cannot be supplied; duplicate email 409, extra/invalid fields 422; plaintext never stored | Unit normalization/hash; register integration and UI |
| AUTH-02 / M / AUTH-01 | User signs in and restores a session | Correct credentials return short JWT and rotated refresh cookie; wrong password/inactive account both generic 401; expired/revoked/invalid JWT 401; browser reload uses refresh once without localStorage tokens | Crypto, token claims, transport, reload smoke |
| AUTH-03 / S / AUTH-02 | User logs out securely | Valid cookie + Origin/CSRF logout revokes session, clears cookies; previous access and refresh are rejected; expired/already-revoked session logout still clears cookies | Revocation/replay/CSRF tests |
| AUTH-04 / S / AUTH-02 | Users are protected from privilege abuse | CUSTOMER cannot call staff/admin mutations; current DB role/active state wins over stale JWT; foreign ticket reads/mutations return 404 with no object details | Role and IDOR matrix |
| CUS-01 / S / AUTH-04 | Customer creates a support request | Valid title 1–120 and description 1–2000 after trimming create OPEN, MEDIUM, unassigned owned ticket with null AI metadata; reject owner/assignee/status/provider injection; no AI request | Create API/DB/UI, zero-network assertion |
| CUS-02 / S / CUS-01 | Customer tracks only own requests | List/search/filter/sort/page scope to authenticated owner; direct foreign ID 404; counts and messages cannot disclose foreign records | Scoped query + pagination tests |
| CUS-03 / S / CUS-02 | Customer converses with support | Own ticket allows public message 1–4000, immutable author/date; whitespace-only invalid; plain text rendered; no author spoofing; resolved ticket must be reopened by staff before reply | Message integration/XSS/UI |
| STF-01 / S / AUTH-04 | Staff finds requests needing work | Queue has search/status/priority/category/assignment filters and stable sort/pagination; empty/loading/error states; total matches same authorization filter | Query tests/UI |
| STF-02 / S / STF-01 | Staff claims an unassigned request | Two concurrent claims with same version yield one success and one 409; staff can only claim self; admin can assign active STAFF or unassign; stale version 409 | Transaction race / RBAC |
| STF-03 / S / STF-02 | Assigned staff replies and updates status | Assigned staff/admin can reply and move OPEN ↔ IN_PROGRESS ↔ RESOLVED including no-op; customers cannot mutate workflow; unassigned/other staff cannot mutate; 409 stale version | Workflow policy matrix |
| STF-04 / S / STF-02 | Human corrects AI labels | Assigned staff/admin patch category/priority with expected version; source/time still identify original AI summary; title/description change by admin invalidates old summary/source/time | Provenance/regression tests |
| ADM-01 / S / AUTH-04 | Admin manages accounts/staff | Admin lists accounts/creates STAFF, changes role/active state; registration never grants STAFF/ADMIN; deactivate revokes sessions; no hard delete; last active ADMIN cannot be removed/demoted | Admin/last-admin concurrency tests |
| ADM-02 / S / ADM-01 | Admin sees overall support KPIs | Total/open/in-progress/resolved, resolution rate and high-priority count agree with scoped DB snapshot; zero total gives 0%; charts by category/priority/status | Aggregate fixture tests/UI |
| ADM-03 / S / CUS-01 | Admin removes a synthetic/demo ticket | Explicit confirmation and version required; admin only; messages cascade, budget records remain with nullable ticket reference; no reuse of deleted highest ID | Delete/ledger persistence tests |
| AI-01 / S / STF-04 | Staff explicitly classifies a ticket in Mock mode | Returns category, priority, summary plus source/time; never changes status; EN/VI and all priorities supported; no external call; existing frozen datasets retained | Existing rules/eval + v2 integration |
| AI-02 / M / AI-01,BUD-01 | Staff uses approved Claude classification | Server configured `claude-haiku-5-5` only; strict local schema; source CLAUDE and UTC time; refuse/truncated/invalid output not persisted; no tools/paid fallback; timeout mapped safely | SDK fake transport tests; Live separately approved |
| AI-03 / S / AI-02 | User avoids stale/duplicate AI results | Expected version and idempotency key required; paid same key+payload replays only if permissions and persisted ticket version still match, otherwise409/404; one physical paid attempt; Mock repeat with stale version409; edit/delete during call prevents stale persistence while preserving spend | Race/idempotency tests |
| BUD-01 / M / AUTH-04 | Owner limits paid operations | Missing grant/rate card/cost bound or exhausted persisted budget denies before network; atomic reservations survive concurrent calls/restart; uncertain billing stays reserved; admin UI alone cannot grant money | Ledger/concurrency/crash tests |
| NFR-01 / S / all screens | Users can operate on mobile/keyboard | Responsive at 360px; labeled inputs, visible focus, semantic headings, accessible dialogs/toasts; loading/empty/error; 401 sign-in, 403 access denied, 409 refresh conflict; no automatic mutation retry | Role-based UI smoke/accessibility checklist |
| NFR-02 / S / data foundation | Owner preserves existing work safely | No startup migration of v1 DB; new v2 DB and fixture import tested; stable IDs and classification fields preserved, legacy owner mapping explicit; rollback leaves source untouched | Backup/import fixture rehearsal |
| NFR-03 / S / all phases | Maintainer retains a reproducible baseline | 119 original backend + 5 original frontend tests remain in v1 lane; additional v2 tests/lint/coverage/TS/build pass; CI Mock only and no secrets | CI matrix and measured evidence |

Ticket transitions intentionally preserve v1's three statuses and all nine
status-to-status pairs; validation additionally checks role, assignment and
version. No new SLA/workflow states. Messages on RESOLVED return 409; authorized
staff/admin can reopen first. Resolution rate means currently RESOLVED / total,
not a time-based SLA. Customer cannot choose operational priority/category during
creation; staff may correct these labels later.

## Cross-artifact mapping

| Requirement group | Screens | API areas | Data / classes |
|---|---|---|---|
| AUTH-* | Login/Register/Access denied | `/auth/*` | User, AuthSession, RefreshToken, AuthService |
| CUS-* | Customer list/new/detail | `/tickets`, `/tickets/{id}/messages` | Ticket.owner_id, TicketMessage, TicketService |
| STF-* | Queue/detail | ticket patch, assignment, classify, messages | Ticket.version/assignee_id, AssignmentService |
| ADM-* | Admin accounts/dashboard | `/admin/users*`, `/dashboard/stats`, ticket delete | AuthService, AuthRepository, TicketService |
| AI-*,BUD-* | Detail AI panel | `/tickets/{id}/classify` | Classifier, ClassificationService, BudgetGuard, AiOperation |
| NFR-* | All | All | migration fixtures, contracts, CI |

Nonfunctional acceptance is demonstrated on synthetic data and isolated databases;
it is not a production penetration test, high availability or vendor cost guarantee.
