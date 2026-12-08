# V2.2 implemented administration overlay

Current scope now includes the final Portfolio core modules. C4 Context and
Container boundaries/stack stay unchanged; ADMIN additionally manages accounts.
No migration or new dependency. The existing dashboard and ticket pages are
reused, not duplicated. New internal component edges:

```mermaid
flowchart LR
  Admin[ADMIN /admin and /admin/accounts] --> UI[AccountsPage / AccountRow]
  UI --> C[Account controller]
  C --> S[Existing AuthService]
  S --> R[Existing AuthRepository]
  R --> DB[(Existing users / auth_sessions)]
  Admin --> D[Existing Dashboard and Ticket pages]
```

Controller validates HTTP/DTO; AuthService owns ADMIN authorization, last-admin
and session policies; repository owns filtered SELECT/count and CAS/session SQL.
BEGIN IMMEDIATE serializes account and ticket writes across SQLite connections.
The existing users(role,is_active) index supports role/state filtering; search
uses escaped substring matching and may scan users (accepted small MVP scale).
Pagination max100 and stable id ordering; no cache/framework/background worker.
Historical descriptions of deferred account management below are superseded.

---
## Historical version design

# V2.1 implemented component overlay

Baseline v2.0.0/3-tier/stack retained. Ticket controller now exposes4 additive
operations, TicketService enforces conversation/assignment policy, and the same
TicketRepository performs scoped message queries/active-STAFF lookup/CAS writes.
BEGIN IMMEDIATE serializes assignment, message and ticket mutations. Network AI
remains outside DB transaction; assigned-actor checks run before dispatch and
before persistence. No ConversationService framework, event bus or new dependency.

React TicketDetail embeds TicketWorkflow/ConversationMessages. TicketList adds
assignee and assignment filter. Existing AuthSession/useResource/toasts/forms
remain. Plain React text rendering; no HTML, polling, WebSocket or chatbot.
No Admin Portal/account-management surface; ADMIN-only staff lookup returns
at most100 active id/display_name pairs, solely for assignment selection.
C4 Context/Container boundaries below are unchanged; new internal component edges:

```mermaid
flowchart LR
  Detail[Existing Ticket Detail] --> W[TicketWorkflow and ConversationMessages]
  W --> C[Existing v2 ticket controller]
  C --> S[Existing TicketService policies]
  S --> R[Existing TicketRepository]
  R --> T[(Tickets assignee and ticket_messages)]
```

---
## Historical v2.0 implemented architecture / archived blueprint

# v2.0 implemented architecture

Current scope is [V2_0_SCOPE.md](V2_0_SCOPE.md). React/TypeScript/Vite and FastAPI/
SQLAlchemy/SQLite remain; backend controllers → services → repositories. One
organization, one API process initially. No conversation/assignment/admin portal.

## C4 Context — current

```mermaid
flowchart LR
  C[Customer] -->|Own tickets and status| S[AI Customer Support System v2.0]
  F[Staff / Admin] -->|Shared support queue and human review| S
  O[Owner local operation] -->|First-run setup and bounded grant| S
  S -.->|Separate approval required; not exercised| H[Claude Haiku 5.5]
```

## C4 Container — current

```mermaid
flowchart LR
  B[Browser] --> SPA[React SPA: auth + shared ticket components]
  SPA -->|Bearer JSON / protected refresh cookie| API[FastAPI: api/v2 only]
  API -->|Scoped SQLAlchemy / short SQLite transactions| DB[(Separate v2 SQLite)]
  API -->|Mock in process| M[Deterministic MockClassifier]
  API -.->|Approved one-shot HTTPS only| H[Claude API]
```

## C4 Component — current API

```mermaid
flowchart TB
  A[Auth controller] --> AS[AuthService]
  T[Ticket / dashboard controller] --> TS[TicketService]
  T --> AS
  TS --> AS
  TS --> BG[BudgetGuard]
  TS --> AI[MockClassifier / ClaudeClassifier]
  AS --> AR[AuthRepository]
  TS --> TR[TicketRepository]
  BG --> BR[BudgetRepository]
  AR --> DB[(SQLite)]
  TR --> DB
  BR --> DB
```

Actual files: controllers/v2_auth.py,v2_tickets.py,v2_dependencies.py;
services/v2/auth.py,tickets.py,budget.py,bootstrap.py; repositories/v2_auth.py,
v2_tickets.py,v2_budget.py; models/v2_entities.py; schemas/v2.py; security/auth.py,
http.py; v2_config.py,v2_database.py,v2_main.py; services/ai/claude.py. Session
factory is per request; policies recheck DB actor/session in the service tier;
repositories bind SQL and scopes. AI network is outside DB transactions.

Frontend AuthSession/AuthProvider/V2App compose existing TicketListPage,
TicketDetailPage,TicketForm,DashboardPage,Layout and toast/resource code. Customer
and Staff routes share components with role-specific controls; backend checks
remain authoritative. No extra frontend framework. Default v2; explicit
VITE_APP_VERSION=v1 enables the legacy UI/API compatibility lane. Backend v1
main.py stays unchanged and is never mounted by v2_main.py.

V2 routes are12 operations from canonical [OpenAPI3.0.3](openapi.yaml). IDs are
canonical signed64 decimal strings and mutations require version CAS. Owner
bootstrap/grant are local commands, not HTTP administration endpoints. Actual
provider key is lazy and inaccessible before runtime approval+persisted grant+
dispatch authorization. Mock is independent. Gemini adapter remains unchanged
for v1; v2 Gemini admission currently fails closed because v2 billing has not
been verified. No paid fallback or Sonnet/Opus path exists.

---
## Archived full-upgrade blueprint — v2.1/v2.2 backlog, not current implementation

# v2 Architecture — proposed C4 and code boundaries

React/TypeScript/Vite + FastAPI + SQLAlchemy/SQLite remain. The backend remains
controllers → services → repositories. These diagrams describe v2 design,
not running containers or added services.

## C4 Context

```mermaid
flowchart LR
  C[Customer] -->|Own requests and messages| S[AI Customer Support System]
  F[Staff] -->|Queue, claim, reply, review AI| S
  A[Admin] -->|Users, assignments, dashboard| S
  O[Owner operational approver] -->|Bounded paid grant and data approval| S
  S -->|Explicit approved minimal ticket text| H[Claude API: Haiku 5.5]
  S -.->|Retained adapter, separate approval only| G[Gemini API]
```

## C4 Container

```mermaid
flowchart LR
  U[Customer / Staff / Admin browser] --> SPA[React TypeScript SPA]
  SPA -->|HTTPS JSON, access JWT; protected refresh cookie| API[FastAPI API: api/v2 only]
  API -->|SQLAlchemy scoped queries / short transactions| DB[(SQLite: v2-only DB)]
  API -->|One-shot approved HTTPS classification| H[Claude Haiku 5.5]
  API -.-> G[Gemini: retained, gated]
  O[Owner local operation] -->|Explicit bounded grant| API
```

Owner grant creation is an authenticated local management command operating
through services/repositories, not a public HTTP endpoint or a separate service.
Frontend never receives provider keys, raw refresh token JSON or password hashes.
Use one same-origin deployment with reverse proxy/TLS when deployment is approved;
local Vite may use exact credentialed CORS origins. No deployment is performed now.

## C4 Component (FastAPI container)

```mermaid
flowchart TB
  R[Versioned auth/ticket/message/admin/dashboard controllers]
  D[Auth dependencies: JWT, session, role, object scope]
  R --> D
  R --> AS[AuthService / UserService]
  R --> TS[TicketService / AssignmentService / MessageService]
  R --> DS[DashboardService]
  TS --> CS[ClassificationService]
  CS --> BG[BudgetGuard: reserve / settle / unknown]
  CS --> CF[Classifier interface]
  CF --> M[MockClassifier]
  CF --> H[ClaudeClassifier]
  CF --> G[GeminiClassifier]
  AS --> REP[User / Session / Ticket / Message / Budget repositories]
  TS --> REP
  DS --> REP
  BG --> REP
  REP --> DB[(SQLite)]
```

Controllers perform DTO validation and HTTP mapping; shared dependencies identify
the actor. Services enforce object authorization as well as business rules so
non-HTTP callers cannot bypass them. Repositories accept explicit scope and
bound parameters; they do not infer roles from client JSON. Classifiers receive
only bounded untrusted text and return validated domain output, never a session.
No SQLAlchemy entity leaked to frontend and no network call inside a write lock.

## Proposed folder structure

```text
frontend/src/
  app/                 router, role shell, session bootstrap
  features/auth/       login/register/session forms and hooks
  features/customer/   own list/new/detail composition
  features/staff/      queue/assignment/detail composition
  features/admin/      account management/dashboard composition
  features/tickets/    shared ticket/thread/AI components
  components/          accessible primitives, states, charts, toast/dialog
  services/            credentialed API client, refresh coordination
  types/               string-ID DTOs and enums
  hooks/               resource invalidation/query state
backend/app/
  main.py              frozen v1 entry point for legacy compatibility tests
  v2_main.py           secured v2 composition; NEVER mounts v1 routers
  controllers/v2/      auth, users, tickets, messages, dashboard
  services/v2/         auth, users, tickets, assignment, messages, budget
  services/ai/         classifier interface and existing Mock/Gemini + Claude
  repositories/v2/     scoped persistence, atomic CAS and ledger transactions
  models/v2_entities.py  isolated v2 metadata and constraints
  schemas/v2/          strict request/response DTOs
  security/            hashing, JWT/cookie/CSRF primitives
  config.py            validated process settings; no frontend secrets
backend/migrations/v2/ proposed repeatable v2-only migration history
backend/tests/v2/      additional unit/integration/security tests
```

Folders are proposals; existing code is unchanged. Do not duplicate pure
classification enums/rules unnecessarily. Auth/security helpers and ORM models
are supporting code, not extra business tiers. Prefer small explicit services
over a generic repository framework or event bus.

## API/versioning and regression boundary

v1's unauthenticated routes and numeric ID contract must not become an accidental
security bypass. Preserve the original v1 factory/contract for its 119 frozen
regression tests, but serve v2 with a separate composition root and **only
`/api/v2/*` secured routes**. Legacy v1 and v2 have separate test DBs/metadata;
never run a public legacy server against the v2 DB. Default v2 startup refuses
the configured v1 DB path and never auto-imports it. This is a version boundary
within the existing stack, not a microservice redesign.

v2 IDs on the wire are canonical positive signed-64 decimal **strings**; reject
noncanonical/out-of-range paths before DB access. This avoids Number precision
loss without changing the frozen v1 OpenAPI. No coercion through JavaScript
Number for IDs. Version counters are bounded safe integers. v2 OpenAPI 3.0.3 is
separate and requires Owner approval before implementation.

SQLite initial deployment is one API process with short transactions and bounded
busy timeout. Single-node persistence is an explicit limit. If measured workload
needs multiple writers, stop and seek architecture approval rather than silently
switching database/queue technology.
