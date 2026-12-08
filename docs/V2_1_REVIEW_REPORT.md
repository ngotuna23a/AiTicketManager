# V2.1 External Review delivery checkpoint

**Gate: V2.1 EXTERNAL REVIEW GATE.**
Source delivery `135d2265402c081908f157567686afec03eda641` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48045331333):314 backend,36 frontend,94.40% combined coverage; Ruff, TypeScript, build and secret scan PASS. All fresh/upgrade synthetic migration, RBAC/ownership/concurrent claim and SQLite rollback regressions are included. Final documentation HEAD is rechecked after publication and supplied in the Owner handoff.

Published source is the previously accepted39-file Conversation/Assignment
implementation. This receipt changes only documentation; final exact-HEAD CI
is additionally verified in the Owner handoff. Main and release tags remain
unchanged. Frozen SQL fixture retained byte-for-byte despite generated trailing
spaces; strict whitespace checks pass on other files. No new implementation,
sandbox investigation, dependency, Live or Owner DB operation. Findings/fixes
below remain unchanged.

---
## Historical implementation review checkpoint

# V2.1 Final Review Report - Core Support Workflow

Date2026-12-08 (Asia/Bangkok). **GO within approved offline/local scope.**
**STOP AT V2.1 FINAL REVIEW GATE.** Baseline/main/tag:
`b3295e6a29e085f495466a618e88185d5b880603`; branch
`feature/v2.1-support-workflow`. HEAD remains the baseline; all changes local,
uncommitted/unpushed. No dependency/stack/account-management/Live/Owner DB change.

## Completed modules

**Conversation:** authorized customer owns the ticket; assigned STAFF and ADMIN
may append plain-text messages1-4000 on non-RESOLVED tickets. Sender/time are
server-controlled. Message insert and ticket version increment commit atomically.
No edit/delete message API, attachment, internal note, WebSocket, notification or
chatbot. Chronological cursor pagination, sender/time/body and composer are in
the existing Detail screen. Existing ADMIN ticket deletion cascades its thread.

**Assignment:** ADMIN assigns/reassigns/unassigns active STAFF; STAFF claims only
unassigned tickets to self. Customer assignment forbidden. Expected-version CAS
under BEGIN IMMEDIATE yields one concurrent winner. Assignee appears on list/
detail, filters All/My tickets/Unassigned. STAFF still reads the shared queue/
messages/dashboard, but only assigned STAFF can process/classify/reply. ADMIN
continues to manage all tickets. Existing v2.0 authorization is intentionally
tightened for STAFF processing; existing imported tickets start unassigned.

Minimal ADMIN-only active STAFF id/display_name lookup supports the selector,
not Account Management. It returns first100 active users; direct assignment API
still validates any active STAFF ID. Admin My tickets is literal assigned-to-self
and normally empty (ADMIN is not an assignable STAFF role).

## Implementation and compatibility

Existing controller -> TicketService -> TicketRepository; reuse AuthSession,
TicketList/Detail, resources/toasts/form and current dependencies. No additional
framework/service layer.4 additive API operations, OpenAPI3.0.3 now16 operations:

- PUT `/api/v2/tickets/{id}/assignment` -> Ticket, expected_version + assignee_id.
- GET/POST `/api/v2/tickets/{id}/messages` -> cursor page or message + updated Ticket.
- GET `/api/v2/staff/assignees` -> ADMIN-only minimal active lookup.

Ticket read DTO adds nullable string assignee_id/name; all IDs stay canonical
signed64 strings. List assignment query is STAFF/ADMIN only (CUSTOMER non-all403).
Paid replay/reservation/dispatch and result persistence all recheck assignment;
pre-dispatch reassignment cancels safely, post-provider reassignment records
known fake usage but blocks stale persistence. Claude adapter/BudgetGuard code,
pricing and credential resolver are unchanged. Conversation is not sent to AI.
Legacy v1 source/tests remain intact. Historical0001 migration bytes unchanged.

## Migration / rollback

Fresh DB reaches v2_0002. Startup refuses existing0001/unknown/v1 instead of
upgrading/resetting it. Existing0001 fixture upgrade requires explicit synthetic
CLI restricted to artifacts/v2_1-synthetic and --synthetic-only. No Owner DB was
opened/copied/migrated. Path/flag does not prove contents are synthetic; never
copy/hardlink Owner DB into the lab. Backup/restore requires matching approved
synthetic source; no destructive downgrade command is provided.

Historical0001 imports current ORM metadata;0002 inspects objects to handle both
fresh already-created fields and true old schema. Frozen v2.0 SQL fixture was
captured before model edits. Tests preserve every original table/row and SQLite
sequence, including tickets/users/auth sessions/refresh digests/AI operations and
reserved budget. A previously signed JWT/session remains usable after upgrade.
Explicit BEGIN IMMEDIATE makes DDL/revision/data rollback atomic; source/post FK
checks and injected failure tests prove unchanged file/schema on failure.

## Verification and Independent Review

| Check | Actual result |
|---|---|
| Backend full suite | **314 PASS89.10s**, including all265 baseline case IDs and49 additions |
| Frontend | **36 PASS**:29 unchanged baseline +7 policy/precision/actual JSX renderer tests |
| Coverage | **94.40% combined**, baseline93.69%;1807/1878 statements96.22%,315/370 branch arcs85.14% |
| Ruff / pip check | PASS, no dependency installation/change |
| TypeScript / production build | PASS; build34 modules |
| API smoke | PASS: PUT CORS preflight200 approved origin,400 foreign origin; spec2.1.0 |
| Schema / upgrade | PASS fresh0002, frozen0001 preservation, signed-session access and fault rollback |
| Secret/path scan | PASS at final seal; known patterns only, private env/template excluded |
| Browser smoke | **NOT VERIFIED**: one inventory attempt failed before UI with Windows sandbox helper setup error; no repair or retry |
| Live / hosted CI / production | **NOT VERIFIED**; no calls/publication/deployment |

Old STAFF workflow/paid fixtures now explicitly start assigned (trusted test
setup, version unchanged); new tests use real unassigned create/claim endpoints.
No existing case is removed. Contract/schema assertions deliberately advance
future-route404 to secured route401,12 to16 operations including PUT, and0001
to0002. The initial focused run had1 obsolete route assertion; fixed before final
full PASS. Frontend compiler-harness incompatibility was fixed using existing
Vite in-memory SSR, no package added. It tests actual React escaping, not browser
interaction. Coverage covers backend app, not migration revision/frontend/Live
behavior; per-file statement/branch gaps remain in the linked evidence.

Independent Review maximum2 rounds completed:

1. **Round1 FAIL:1 P2**, confirmed SQLite legacy transaction partial DDL commit
   on failed migration. Independent44 focused backend and36 frontend tests PASS;
   no other confirmed RBAC/IDOR/paid replay/CAS/XSS bypass.
2. **Fix:** explicit BEGIN IMMEDIATE before SELECT/DDL, FK preflight, retained
   postcheck. Regression rejects orphan source unchanged and injects an exception
   after real Alembic DDL to verify byte-for-byte rollback. **Round2 PASS**,9
   migration tests independently PASS0.35s; no open P0/P1/P2 within scoped review.
   Final314 full suite ran after this fix.

## Residual limitations / gate

Browser/responsive interaction is not re-verified; prior screenshots are v2.0
historical. Thread sender ID/body/date are immutable through API; display name
reflects current User name. STAFF directory is capped100. SQLite single-node,
remaining coverage gaps, Live/provider invoice and production operations remain
uncertified. No new dependency advisory-database audit or hosted CI was run.
Existing Live permission remains revoked; no key read/grant/runtime created.
Only synthetic TestClient/pytest DBs were used and managed clients/engines closed;
no owned network server or browser remained. Owner .env/private template and DB
are preserved. No commit/push/merge/tag/release, no v2.2 implementation.

**PASS:** both core modules, focused security/migration/regressions, build/lint,
OpenAPI/design synchronization and final Independent Review. **FAIL:** no open
failure after fix. **NOT VERIFIED:** browser UI smoke, Live, production, hosted
CI/advisory audit. Await Owner review, no further work automatically.

[Detailed evidence/changed files/coverage gaps](V2_1_TEST_EVIDENCE.json),
[ERD/migration](v2/DATA_MIGRATION.md), [OpenAPI](v2/openapi.yaml),
[Security Model](v2/SECURITY_MODEL.md), [README](../README.md).

---
## Original Research / Minimal Design checkpoint

# V2.1 Core Support Workflow - minimal design

Baseline b3295e6a29e085f495466a618e88185d5b880603; branch feature/v2.1-support-workflow.
GO within approved scope. No dependency/stack/new module/Live/Owner DB change.

- Conversation: own CUSTOMER, assigned STAFF or ADMIN may append1-4000 trimmed
  plain-text characters to a non-RESOLVED ticket using expected_version. No
  author spoof/edit/delete endpoint. Read own/shared scope; cursor oldest-first
  pages default50/max100. Existing ADMIN ticket deletion cascades its messages.
- Assignment: nullable assignee_id; only active STAFF targets. ADMIN assigns/
  changes/unassigns; STAFF may claim only unassigned to self. BEGIN IMMEDIATE
  and expected_version CAS serialize concurrent claims. Every successful message/
  assignment increments the ticket version. Assigned STAFF only may mutate/
  classify/reply; shared read/dashboard stay available. AI checks assignment
  again before dispatch and after provider return. No changes to paid gates.
- Four additive endpoints: PUT tickets/{id}/assignment; GET/POST tickets/{id}/messages;
  GET staff/assignees (ADMIN-only minimal id/display_name active-STAFF lookup,
  no account management). Optional assignment=all|mine|unassigned on ticket list;
  CUSTOMER non-all rejected. TicketRead adds nullable assignee_id/name.
- Keep3-tier TicketService/TicketRepository/controller; reuse existing UI/pages,
  resource/toast/session helpers. Plain React text, no HTML rendering.
- v2_0002 adds nullable FK via SQLite ADD COLUMN, message table/indexes. Historical
  0001 uses current ORM metadata:0002 inspects existing fresh fields/tables before
  adding, without changing0001 or rebuilding tickets. Frozen baseline SQL fixture
  proves true old-schema upgrade and data/session/ledger preservation.
- Startup only creates NEW head schema or reopens exact head. Explicit synthetic
  migration CLI restricted to artifacts/v2_1-synthetic; existing Owner/v1 files
  are never automatically upgraded. No destructive downgrade; restore an approved
  backup with matching source. Tests use synthetic fixtures only.
- Retain265/29 cases; old workflow tests need an explicitly assigned STAFF fixture
  under the new policy, and schema assertions advance to0002. New tests start
  unassigned and cover IDOR, active targets, concurrent CAS, XSS text, resolved
  messages, stale versions, paid recheck races, pagination/persistence/migration.

Independent Review max2 rounds. Browser sandbox failure: NOT VERIFIED, no repair.
Stop at V2.1 FINAL REVIEW GATE. No commit/push/merge/tag/release.
