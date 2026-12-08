# v2.2.0 - Complete Portfolio MVP

AI Customer Support System completes its approved Core Modules as an Offline
Portfolio MVP. Final External Review: PASS within offline scope at
`c0629a6b9626552bb9a36e2954cd243d4e20c015`. This release preparation changes only
README, these notes, PROGRESS and HANDOFF. Source/schema/dependencies stay frozen.
React/TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and backend three-tier are unchanged.

## Completed business workflow

- Authentication: CUSTOMER-only public registration; Argon2id password hashing;
  JWT access plus rotating server-backed refresh sessions and secure logout.
- Customer Portal: create and track only owned tickets; conversation with support.
- Staff Portal: shared queue/dashboard, search/filter/sort/pagination, claim
  unassigned requests and process/classify/reply only on assigned tickets.
- Conversation: immutable plain-text messages with sender/time and cursor pages;
  resolved tickets reject replies until support reopens them. No attachments/chatbot.
- Assignment: ADMIN assigns/reassigns/unassigns active STAFF; versioned atomic
  checks prevent concurrent claims/edits from silently overwriting each other.
- Admin Portal reuses the existing Dashboard and Ticket screens. One Account
  Management screen lists/searches/filters accounts, creates STAFF with explicit
  passwords and changes roles/active states. No hard-delete/default password.
- Serialized last-active-ADMIN protection and CAS versions; effective account
  changes revoke all sessions atomically. Reactivation cannot revive old sessions.
  Existing ticket ownership, messages, assignment references and AI ledger survive.
- AI classification: deterministic EN/VI Mock, structured category/priority/summary
  and human review. Claude adapter and persisted Budget Guard are implemented
  and tested offline; Claude Live is NOT VERIFIED. Mock is not a real LLM.

## Verification and security

**410 automated tests PASS:366 backend +44 frontend.** Combined backend coverage
**94.68%** (1904/1975 statements 96.41%;339/394 branch arcs 86.04%). All 314 backend
and 36 frontend prior regression cases retained. Ruff, TypeScript, build and
known-pattern secret/path scans PASS. Backend ADMIN/RBAC, ownership/IDOR,
privilege escalation, last-admin/concurrent CAS, session revocation/refresh denial,
reactivation, invalid assignee, persistence and synthetic fresh/upgrade/rollback
regressions are included. Strict DTOs and canonical string IDs; no password/hash/
token in account responses. Two Independent Review rounds PASS; no open P0/P1/P2.
Prior local test/contract harness fixes and measured coverage gaps remain disclosed
in [review](V2_2_REVIEW_REPORT.md) and [evidence](V2_2_TEST_EVIDENCE.json).

Reviewed [exact-HEAD hosted CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48060088686)
passed 366/44 and 94.68%. Publication requires separate final feature, PR and
merged-main CI PASS at their exact SHAs. Final main/tag/PR/CI URLs are recorded
in the published Release execution receipt; they are not guessed in this commit.
No actual credentials, private databases, browser profiles or runtime artifacts
are included. Owner .env and private .env.example changes remain untouched.
Dependency versions and migration history are unchanged; no fresh advisory scan
or formal penetration-test certification is claimed.

## Known limitations

- **Claude Live NOT VERIFIED. Live requests: 0.** Prior attempts stopped before
  provider dispatch; no API key or adapter defect is inferred. Live approval is
  revoked, and this release does not access provider credentials or create grants.
- **Browser UI smoke NOT VERIFIED**; screenshots/UI groups are historical and
  actual JSX tests do not substitute for browser/responsive/accessibility E2E.
  No Windows sandbox investigation is performed.
- **Production readiness NOT VERIFIED**: no deployment, TLS/proxy operations,
  penetration/load/WCAG certification, MFA, email verification or password recovery.
- Mock uses deterministic rules with known ambiguity/negation/priority errors;
  it is not an LLM and synthetic results are not general-world accuracy claims.
- Persistent Budget Guard provides conditional per-database admission and
  conservative estimated accounting, not a provider invoice hard cap.
- SQLite single-node/write-lock limits, substring account-search scans, refresh
  races requiring explicit login, and remaining coverage gaps are accepted MVP
  limits. Staff selector returns first100 active STAFF; account list is paginated.
- No v2.2 schema change and no automatic Owner DB migration. Fresh/upgrade tests
  use synthetic databases only; Owner data/config is never migrated or modified.
  Ineligible historical assignee references remain until ADMIN reassigns them.
- No account profile/password edit, reset, hard-delete, notification, WebSocket,
  attachment, RAG or further functional module belongs to this completed scope.

## Fresher CV summary (verified scope)

**AI Customer Support System - Complete Portfolio MVP**

GitHub: https://github.com/ngotuna23a/AiTicketManager

Stack: React, TypeScript, Vite, Python, FastAPI, SQLAlchemy, SQLite, JWT, Argon2id.

- Built Customer, Staff and Admin workflows for ticket tracking, assignment,
  plain-text conversations and account administration using a three-tier backend.
- Enforced RBAC, ticket ownership, optimistic concurrency and atomic session
  revocation, including protection against concurrent removal of the last ADMIN.
- Implemented deterministic Mock classification, a structured-output Claude
  adapter and persistent Budget Guard; Claude Live remains unverified.
- Validated 410 automated tests (366 backend/44 frontend) with 94.68% combined
  backend coverage and CI checks for lint, type safety, build and secret patterns.

Release: https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.2.0

## Final gate

Core functional development is complete. Stop at **PROJECT COMPLETED - FINAL
OWNER REVIEW GATE** after feature/PR/main CI and annotated tag/Release verification.
No additional module development, deployment or Live test starts automatically.

[Offline Quickstart / synthetic accounts](../README.md),
[C4](v2/ARCHITECTURE.md), [ERD](v2/DATA_MIGRATION.md),
[OpenAPI3.0.3](v2/openapi.yaml), [security model](v2/SECURITY_MODEL.md).
