# V2.2 schema reuse / no migration

Revision remains **v2_0002**; historical0001/0002 migrations are unchanged.
Existing users columns id/email_normalized/display_name/password_hash/role/
is_active/version/created_at/updated_at already support account management.
Existing auth_sessions.revoked_at handles complete session revocation. No DDL,
Owner database migration, row deletion or new table/index is required.

```mermaid
erDiagram
  USERS ||--o{ AUTH_SESSIONS : authenticates
  AUTH_SESSIONS ||--o{ REFRESH_TOKENS : rotates
  USERS ||--o{ TICKETS : owns
  USERS o|--o{ TICKETS : assigned_reference
  USERS ||--o{ TICKET_MESSAGES : immutable_sender
  TICKETS ||--o{ TICKET_MESSAGES : contains
  USERS {
    integer id PK
    string role
    boolean is_active
    integer version
    string password_hash
  }
```

Account update and session revocation commit/rollback together. Removing STAFF
eligibility does not erase assignment/history; ADMIN may reassign. Reactivation
does not resurrect sessions. Existing SQLite files need no schema upgrade from
v2.1. Any operational use of Owner data remains outside this synthetic-only task.
Application rollback to v2.1 uses the same schema; prior revoked sessions stay
revoked. Existing fresh/upgrade and DDL rollback regression tests remain required.

---
## Historical version design

# V2.1 ERD / synthetic-only migration overlay

Revision v2_0002 adds nullable tickets.assignee_id -> users.id, index
ix_tickets_assignee_status(assignee_id,status,updated_at,id), and ticket_messages
(id AUTOINCREMENT, ticket_id CASCADE FK, sender_id users FK, body1-4000,
created_at), indexed by(ticket_id,id). Message author/body/date have no update/
delete API. Existing ADMIN ticket deletion cascades its messages, while AI ledger
continues to survive with nullable ticket reference.

```mermaid
erDiagram
  USERS ||--o{ TICKETS : owns
  USERS o|--o{ TICKETS : assigned_staff
  TICKETS ||--o{ TICKET_MESSAGES : contains
  USERS ||--o{ TICKET_MESSAGES : sends
  TICKETS {
    integer id PK
    integer owner_id FK
    integer assignee_id FK
    integer version
  }
  TICKET_MESSAGES {
    integer id PK
    integer ticket_id FK
    integer sender_id FK
    text body
    datetime created_at
  }
```

NEW DB initialization reaches0002. Existing0001/unknown DB startup is refused;
there is no automatic Owner DB migration. Historical0001 is unchanged and uses
current metadata, so0002 checks existing fresh columns/tables before ADD DDL.
A frozen synthetic v2.0 SQL fixture independently exercises the true old schema.

Approved lab upgrade only: place an existing **synthetic**0001 fixture under
repository artifacts/v2_1-synthetic/, preserve a pre-upgrade synthetic backup,
stop its test runtime, then from backend/ run:

```powershell
..\.venv\Scripts\python.exe -m app.v2_migrate --database ..\artifacts\v2_1-synthetic\example.db --synthetic-only
```

The CLI resolves/restricts paths to that lab, requires existing .db/0001 and an
explicit flag, and refuses other paths before opening the DB. The path/flag is
an operator safety boundary, not proof that copied contents are synthetic. Never
place/hardlink an Owner DB there. This task upgrades only test fixtures.

Explicit BEGIN IMMEDIATE starts a real SQLite transaction before SELECT/DDL;
FK checks run before and after Alembic. Injected post-DDL failure preserves the
original file hash/schema/revision/data. Successful upgrade keeps existing rows,
SQLite sequences, JWT sessions, refresh digests and AI ledger. No downgrade:
rollback means restore the retained synthetic pre-upgrade backup with matching
v2.0 source; do not overwrite current data or run destructive downgrade commands.

---
## Historical v2.0 ERD and full-upgrade blueprint

# v2.0 implemented ERD / safe initialization

Canonical migration revision:v2_0001. A NEW file is reserved with O_EXCL, then
Alembic creates the v2 schema/categories and capped budget account. Existing v2
with exact revision may reopen; unknown/v1 schemas or another revision are
refused without upgrade/reset. No Owner DB was inspected or migrated. Synthetic
legacy refusal tests compare bytes before/after. No automatic downgrade.

```mermaid
erDiagram
  USERS ||--o{ AUTH_SESSIONS : authenticates
  AUTH_SESSIONS ||--o{ REFRESH_TOKENS : rotates
  USERS ||--o{ TICKETS : owns
  CATEGORIES o|--o{ TICKETS : categorizes
  AI_BUDGET_ACCOUNTS ||--o{ LIVE_APPROVAL_GRANTS : limits
  LIVE_APPROVAL_GRANTS ||--o{ AI_OPERATIONS : authorizes
  USERS ||--o{ AI_OPERATIONS : requests
  TICKETS o|--o{ AI_OPERATIONS : references
  USERS {
    integer id PK
    string email_normalized UK
    string display_name
    string password_hash
    string role
    boolean is_active
    integer version
    datetime created_at
    datetime updated_at
  }
  AUTH_SESSIONS {
    string id PK
    integer user_id FK
    integer expires_at
    integer revoked_at
  }
  REFRESH_TOKENS {
    string digest PK
    string session_id FK
    integer expires_at
    integer consumed_at
  }
  AUTH_THROTTLE {
    string key_digest PK
    integer window PK
    integer attempts
    integer expires_at
  }
  CATEGORIES {
    integer id PK
    string code UK
    string name
  }
  TICKETS {
    integer id PK
    integer owner_id FK
    integer category_id FK
    string title
    string description
    string status
    string priority
    string summary
    string classification_source
    datetime classified_at
    integer version
    datetime created_at
    datetime updated_at
  }
  AI_BUDGET_ACCOUNTS {
    string id PK
    integer cap_micro_usd
    integer usable_micro_usd
    integer spent_micro_usd
    integer reserved_micro_usd
    boolean disabled
  }
  LIVE_APPROVAL_GRANTS {
    string id PK
    string budget_id FK
    string provider
    string model
    string approval_reference
    integer expires_at
    integer revoked_at
    integer request_limit
    integer requests_consumed
    integer cost_limit_micro_usd
    integer reservation_micro_usd
    boolean bounds_verified
    boolean rates_verified
  }
  AI_OPERATIONS {
    string id PK
    string grant_id FK
    integer ticket_id FK
    integer requested_by FK
    string idempotency_key
    string request_hash
    integer ticket_version
    string provider
    string model
    string state
    integer reserved_micro_usd
    integer actual_micro_usd
    integer input_tokens
    integer output_tokens
    string rate_card_version
    integer persisted_ticket_version
    datetime created_at
    datetime settled_at
  }
```

alembic_version additionally records schema revision. No assignee/message tables
or columns. Ticket IDs AUTOINCREMENT; owner/category FKs RESTRICT, AI operation
ticket FK SET NULL retains accounting on delete. Enum/length/provenance checks
and version bounds enforced. Indexes:users(role,is_active), sessions(user_id),
refresh(session_id), throttle(expires_at), tickets(owner_id,created_at,id),
tickets(status,priority,created_at,id), operations(grant_id,state) and unique
(requested_by,idempotency_key); normalized email unique. Budget cap<=5,000,000
microUSD, usable<=cap; admission checks spend+reserved atomically. Exceptional
actual debt is recorded even above cap and disables new paid admission.

First-run bootstrap only creates prompted ADMIN/STAFF in a new DB; public signup
creates CUSTOMER. Password hashes and refresh digests only; never plaintext
credentials. Session/grant expiry is epoch seconds; ticket/account timestamps
are UTC. SQLite foreign keys ON each connection and bounded5-second busy timeout.
No legacy import implemented. Before v2.1/v2.2, Owner must approve repeatable
revision upgrades and fresh-vs-upgrade fixture tests; never alter Owner DB now.

---
## Archived full-upgrade ERD/import proposal — future backlog only

# v2 ERD and Database Migration Plan

Design only. No database has been opened, copied, imported or migrated here.
New schema/API require Owner design approval; actual import needs separate data
approval. Existing v1 entities and database remain unchanged.

```mermaid
erDiagram
  USERS ||--o{ AUTH_SESSIONS : authenticates
  AUTH_SESSIONS ||--o{ REFRESH_TOKENS : rotates
  USERS ||--o{ TICKETS : owns
  USERS o|--o{ TICKETS : assigned_staff
  CATEGORIES o|--o{ TICKETS : categorizes
  TICKETS ||--o{ TICKET_MESSAGES : contains
  USERS ||--o{ TICKET_MESSAGES : authors
  AI_BUDGET_ACCOUNTS ||--o{ LIVE_APPROVAL_GRANTS : limits
  LIVE_APPROVAL_GRANTS ||--o{ AI_OPERATIONS : authorizes
  TICKETS o|--o{ AI_OPERATIONS : referenced_by
  USERS ||--o{ AI_OPERATIONS : requests
  USERS {
    integer id PK
    string email_normalized UK
    string password_hash
    string display_name
    string role
    boolean is_active
    integer version
    datetime created_at
    datetime updated_at
  }
  AUTH_SESSIONS {
    string id PK
    integer user_id FK
    datetime expires_at
    datetime revoked_at
  }
  REFRESH_TOKENS {
    string digest PK
    string session_id FK
    datetime expires_at
    datetime consumed_at
  }
  AUTH_THROTTLE_BUCKETS {
    string key_digest PK
    datetime window_start PK
    integer attempt_count
    datetime expires_at
  }
  CATEGORIES {
    integer id PK
    string code UK
    string name
  }
  TICKETS {
    integer id PK
    integer owner_id FK
    integer assignee_id FK
    integer category_id FK
    string title
    string description
    string status
    string priority
    string summary
    string classification_source
    datetime classified_at
    integer version
    datetime created_at
    datetime updated_at
  }
  TICKET_MESSAGES {
    integer id PK
    integer ticket_id FK
    integer author_id FK
    string author_role_at_send
    string body
    datetime created_at
  }
  AI_BUDGET_ACCOUNTS {
    string id PK
    integer cap_micro_usd
    integer usable_micro_usd
    integer spent_micro_usd
    integer reserved_micro_usd
    integer version
  }
  LIVE_APPROVAL_GRANTS {
    string id PK
    string budget_id FK
    string provider
    string model
    integer request_limit
    integer requests_consumed
    integer cost_limit_micro_usd
    datetime expires_at
    datetime revoked_at
    string approval_reference
  }
  AI_OPERATIONS {
    string id PK
    string grant_id FK
    integer ticket_id FK
    integer requested_by FK
    string idempotency_key
    string request_hash
    integer ticket_version
    string provider
    string model
    string state
    integer reserved_micro_usd
    integer actual_micro_usd
    integer input_tokens
    integer output_tokens
    string rate_card_version
    integer persisted_ticket_version
    datetime created_at
    datetime settled_at
  }
```

## Constraints and indexes

- Integer entity IDs: SQLite AUTOINCREMENT, range 1..9223372036854775807;
  serialize as strings in v2. Account/session/grant/operation IDs are random UUIDs.
- User: email max254 normalized/case-insensitive unique; display_name 1..80;
  role CHECK CUSTOMER/STAFF/ADMIN; active required; version starts1. Password
  hash only, never response DTO. No hard-delete user endpoint.
- Ticket: required owner; optional active-STAFF assignee enforced by service;
  title1..120, description1..2000, summary nullable1..300; status/priorities and
  category codes unchanged. Source CHECK MOCK/GEMINI/CLAUDE or NULL; summary,
  source and classified_at must be jointly set/cleared. Version starts1 and
  increments for every ticket/assignment/classification mutation.
- Message: body1..4000, immutable author/role snapshot/time, no internal flag;
  ticket ON DELETE CASCADE, user RESTRICT. Message writes also atomically verify
  ticket version/status, increment its version/updated_at, and return it.
- User/category FKs RESTRICT; keep disabled users for history. AI ticket FK
  ON DELETE SET NULL so deleting a ticket never deletes billing records.
- Refresh digests unique (SHA-256 of high-entropy random opaque tokens, not
  password hashing); keep consumed tokens through family expiry for replay
  detection. Session belongs to one user; all timestamps canonical UTC.
- Ledger/grants: nonnegative accounting integers, `usable <= cap`; admission
  requires `spent + reserved + new_reservation <= usable`. Do not add a DB CHECK
  that would prevent recording exceptional actual cost above the cap: record
  the debt and disable paid admission instead. Used requests never decrease
  automatically. Unique `(requested_by,
  idempotency_key)` across operation lifetime; include ticket/provider/version
  and input digest in request_hash. Never store raw prompt/key/headers in ledger.
  Store the successfully persisted ticket version for safe idempotent replay:
  return the current ticket only when that version still matches; otherwise409
  with no redispatch. A deleted ticket returns404. No prompt/output snapshot is
  needed in the spend ledger.
- Indexes: users(email_normalized UNIQUE), users(role,is_active,id),
  sessions(user_id,revoked_at), refresh(session_id,expires_at),
  tickets(owner_id,created_at,id), tickets(assignee_id,status,updated_at,id),
  tickets(status,priority,created_at,id), messages(ticket_id,id),
  operations(grant_id,state), operations(requested_by,idempotency_key UNIQUE).
  Fixed four categories seeded idempotently. Literal LIKE search remains a
  bounded scan; no FTS dependency until measurements justify scope approval.
- Supporting auth-throttle persistence (not a product module): keyed digest of
  normalized account/IP and time window with attempt_count/expires_at, indexed
  by expiry; bounded cleanup and retention. Never store raw attempted passwords.
- Foreign keys enabled on every connection; short busy timeout and bounded
  service error mapping. WAL is optional after backup/concurrency testing;
  copying only the main file during live WAL writes is forbidden.

## Migration/import steps — future explicit approval only

1. Freeze selected source DB path and obtain Owner data-operation approval.
   Never infer it from private env contents or use a live DB as a test fixture.
2. Obtain a consistent backup with SQLite backup API (or fully stopped DB under
   Owner control), verify integrity and preserve source metadata. The backup API
   provides a consistent snapshot; manual file copy during writes is unsafe.
   [SQLite backup documentation](https://sqlite.org/backup.html)
3. Create a **new** v2 database at a different verified absolute path, with
   versioned migrations, constraints and seeded categories. No startup ALTER
   or silent destructive reset; current `.env` is never rewritten by migration.
4. Create an inactive reserved `legacy-import@example.invalid` CUSTOMER with
   unusable credentials. Map all imported legacy tickets to it unless Owner
   supplies an approved ownership mapping. Never expose imported tickets to an
   arbitrary newly registered customer. Admin can review these tickets; customer
   reassignment UI is outside MVP and needs separate approval if later needed.
5. Import exact legacy ticket IDs/text/enums/source/times; assignee NULL,
   version1; no fabricated conversation or fresh AI calls. Existing MOCK/GEMINI
   sources remain valid; record only migration counts/digests, no private text.
6. Preserve source AUTOINCREMENT high-water mark if present; for older schemas
   use max imported ID and explicitly document that previously deleted unknown
   IDs cannot be reconstructed. Verify next inserted ID exceeds the retained
   high-water mark. Historic URLs are versioned, never silently redirected.
7. Compare row counts, IDs and field digests; run foreign_key_check,
   integrity_check, uniqueness checks and synthetic auth/ownership smoke against
   the copy. Test rollback and restore a verified copy before switching any app.
8. Owner explicitly approves cutover. Keep v1 stopped or local-only against its
   own DB; v2 refuses v1 schema/path. Retain immutable backup, new path and exact
   migration version in a private operations record. No DB assets enter Git.

Rollback before cutover: discard no files automatically; keep source unchanged
and stop the new process. Rollback after v2 writes requires an Owner-approved
data reconciliation plan; do not downgrade v2 rows into v1 or lose messages/users.
The current task performs none of these steps. New empty v2 DB MVP is allowed as
a future simpler alternative; actual legacy import is optional and gated.
