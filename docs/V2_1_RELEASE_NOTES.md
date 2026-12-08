# v2.1.0 - Core Support Workflow

AI Customer Support System now includes Ticket Conversation and Assignment,
reusing the existing React/TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and
three-tier architecture. External Review PASS within offline scope at
`0fc3d7f59c2cd133fb1885118ea9fbbca7da7559`. Final release preparation changes
only README, these notes, PROGRESS and HANDOFF; source/dependencies are frozen.

## Completed

- CUSTOMER reads/sends plain-text messages only on owned tickets; assigned STAFF
  replies; ADMIN may reply to any non-resolved ticket. Sender/content/time are
  server controlled, immutable through message API. No replies on RESOLVED.
- Conversation appears in the existing Ticket Detail with cursor pagination.
  No WebSocket, attachment, notification, internal note, message edit/delete or
  chatbot. Existing ADMIN ticket deletion cascades its conversation.
- ADMIN assigns/reassigns/unassigns active STAFF. STAFF claims unassigned tickets
  to self, with atomic expected-version checks and a single concurrent winner.
- STAFF still sees shared queue/dashboard but only processes/classifies/replies
  on assigned tickets. List/detail show assignee; All/My tickets/Unassigned filters.
- Four additive secured endpoints; canonical string IDs and16-operation OpenAPI3.0.3.
- Fresh v2_0002 and explicit synthetic v2_0001 upgrade preserve tickets, users,
  sessions, AI ledger and sequences. Startup never automatically upgrades Owner
  DB. Historical0001 stays unchanged. Explicit BEGIN IMMEDIATE, FK preflight and
  fault-injection tests preserve full schema/data/revision rollback.

## Verification

**350 automated tests PASS:314 backend +36 frontend.** Combined backend coverage
**94.40%** (1807/1878 statements96.22%,315/370 branch arcs85.14%). Ruff,
TypeScript, build and secret scans PASS. Fresh/upgrade synthetic migration,
RBAC/ownership/IDOR, concurrent claim/reply-vs-resolve, stale versions, message
validation, actual JSX text escaping, persistence and SQLite rollback regressions
are included. Feature/PR/merged-main CI must all PASS before tag/publication;
final exact SHAs and run URLs appear in the published Release execution receipt.

Independent Review Round1 found one P2 migration partial-DDL commit in SQLite
legacy transaction mode. Explicit BEGIN IMMEDIATE/FK preflight fixed it;
Round2 PASS, no open P0/P1/P2 within scope. Regression tests include injected
post-DDL rollback and existing signed-session access after synthetic upgrade.
No new code or dependency belongs to this release-preparation phase.

## Known limitations

- **Browser UI smoke NOT VERIFIED**: Windows sandbox helper could not initialize.
  No sandbox investigation or new browser smoke is performed in this release.
  Existing screenshots/UI groups are historical, not a new smoke run.
- **Claude Live and production readiness NOT VERIFIED.** Actual Claude Live
  requests0. No key or adapter defect is inferred. Live authorization remains
  revoked; no provider key access, Live grant or provider request is performed.
- Mock is deterministic rules, not an LLM. Existing persistent Budget Guard is
  a conditional per-database admission control, not a provider invoice hard cap.
- **No automatic Owner DB migration.** Fresh setup uses a new DB. The explicit
  migration command accepts synthetic lab fixtures only; no Owner DB/config is
  accessed or changed. No destructive downgrade is included.
- Minimal assignable-STAFF lookup returns first100 active entries. Sender identity/
  content/date are immutable, but display_name follows the current profile.
- SQLite single-node/operational limits and remaining coverage gaps remain.
  Fresh advisory-database audit/clean-clone installation are not claimed here.

Remaining roadmap: **v2.2 Admin Portal and Account Management only**. No v2.2
implementation or automatic deployment starts after this release.

[README / Mock Quickstart](../README.md), [review report](V2_1_REVIEW_REPORT.md),
[test evidence and gaps](V2_1_TEST_EVIDENCE.json), [ERD/migration](v2/DATA_MIGRATION.md),
[OpenAPI](v2/openapi.yaml), [Security Model](v2/SECURITY_MODEL.md).

Final execution receipt: https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.1.0

**STOP AT V2.1 RELEASE COMPLETED - OWNER REVIEW GATE.**
