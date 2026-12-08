# v2.0.0 - Offline MVP

AI Customer Support System extends the ticket manager with authenticated
customer-owned support requests and a shared staff/admin workspace. Owner
approved an **Offline MVP** release after external review within the conditional
offline scope. React/TypeScript/Vite, FastAPI, SQLAlchemy/SQLite and the backend
three-tier architecture are unchanged.

## Delivered

- CUSTOMER registration, login/logout, Argon2id hashing, short JWT access tokens,
  rotating hashed refresh tokens, server-session revocation, CSRF/Origin checks.
- Backend RBAC for CUSTOMER/STAFF/ADMIN and ticket ownership enforcement.
  Public registration cannot choose privileged roles; first-run local bootstrap
  prompts for initial synthetic ADMIN/STAFF accounts without hardcoded passwords.
- Customer ticket creation/own-ticket tracking; shared staff queue, dashboard,
  search/filter/sort/pagination, classification and human edits. ADMIN additionally
  edits ticket text/deletes; no dedicated Admin Portal is included.
- Deterministic English/Vietnamese Mock classifier; it is not an LLM and has
  documented ambiguous/negation/priority limitations and synthetic holdout errors.
- Retained Haiku-only Claude adapter and persistent Budget Guard: explicit grants,
  atomic reservations, concurrency/idempotency checks, bounded one physical send,
  no SDK retry, redirect or paid fallback, uncertain-reservation preservation.
- Signed64 identifier handling, fresh-v2 non-reused IDs, versioned mutations;
  cross-tab identity and lazy credential-alias remediation with regression tests.

## Verification and scope

Release source baseline: `15f40270bd96c55b096baf589bdbec647fd16ff8`.
This final release preparation changes documentation/evidence only.

- 265 backend tests and 29 frontend tests PASS; Ruff, TypeScript and build PASS.
- Combined backend coverage 93.69%: statements 1632/1704 (95.77%), branches 270/326
  (82.82%). Uncovered paths are recorded in release evidence, not hidden.
- Hosted feature and merged-main CI must pass at exact HEAD before publication;
  final SHAs/run URLs are attached to the published GitHub Release receipt.
- CI uses Mock/fake transports and no provider secrets. Current secret scans and
  pip compatibility checks pass; dependency advisory audits remain point-in-time
  historical evidence, not a fresh vulnerability-database certification.
- Historical synthetic screenshots/39 UI smoke groups are retained. **UI smoke
  was not rerun for this release.** Current automation could not initialize.

## Claude Live - NOT VERIFIED

The approved Live E2E stopped before execution because Windows sandbox helpers
prevented native/browser automation startup. **Actual Claude Live requests: 0**;
no key was loaded, Live DB/runtime/grant created or provider endpoint called.
No API-key or adapter defect is established by this environment blocker.
Owner revoked Live authorization for this release; no investigation/retry follows.

The accepted budget design uses input 1M/output 1024, estimated 502,560 microUSD,
reservation 550,000/request 1 and per-DB cap $5/usable $4. Owner Console Global
inference evidence is not Admin API verification. Reservation/local ledger is
**not a provider invoice hard cap**; cache/geo modifiers and external spend
are outside the proof. Authentication, real structured output, usage/geography,
API-DB-UI persistence/manual editing of a Live result and invoice remain NOT VERIFIED.

## Known limitations and deferred roadmap

**Production readiness NOT VERIFIED.** No production deployment, TLS/proxy
operations, formal penetration/load/WCAG certification, MFA, email verification
or password recovery is claimed. SQLite single-node and session-maintenance
limits remain. Existing Owner/v1 databases are not automatically migrated;
bootstrap requires a new v2 database and there is no destructive rollback.

- v2.1: Ticket Conversation and Assignment.
- v2.2: dedicated Admin Portal, Account Management and employee management.
- Future separately approved version: Claude Live verification after an available
  UI environment and renewed bounded Owner authorization.

No application source/dependency/Owner DB/private configuration change belongs
to this release preparation. Tag v1.0.0 and existing history are preserved; merge
uses a merge commit, no force push or history rewrite.

[English Mock Quickstart](../README.md), [architecture](v2/ARCHITECTURE.md),
[ERD/migration](v2/DATA_MIGRATION.md), [OpenAPI3.0.3](v2/openapi.yaml),
[release evidence](V2_RELEASE_EVIDENCE.json), [security audit](V2_SECURITY_AUDIT.md),
[Claude E2E history](CLAUDE_E2E_REPORT.md).

Final execution receipt: https://github.com/ngotuna23a/AiTicketManager/releases/tag/v2.0.0

Stop at **V2.0 RELEASE COMPLETED - OWNER REVIEW GATE**. No v2.1/v2.2 work starts.
