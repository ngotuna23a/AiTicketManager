# Phase 3 — Architecture

## C1 — System Context

```mermaid
flowchart LR
  Staff[Support Staff] --> System[AI Ticket Management System]
  System -->|Optional explicit classification, HTTPS JSON| Gemini[Gemini API]
```

## C2 — Containers (not Docker)

```mermaid
flowchart LR
  Staff[Support Staff] --> SPA[React SPA / Vite]
  SPA -->|HTTP JSON, localhost| API[FastAPI application]
  API -->|SQL via SQLAlchemy| DB[(SQLite)]
  API -->|Optional HTTPS JSON| Gemini[Gemini API]
```

## C3 — Backend Components

```mermaid
flowchart TD
  subgraph Presentation
    TR[controllers/tickets.py router]
    DR[controllers/dashboard.py router]
  end
  subgraph BusinessLogic
    TS[TicketService]
    DS[DashboardService]
    AI[AIClassifier Protocol]
    Mock[MockClassifier]
    Gemini[GeminiClassifier]
    TS --> AI
    Mock -. implements .-> AI
    Gemini -. implements .-> AI
  end
  subgraph DataAccess
    Repo[TicketRepository]
    Session[DB session]
    Repo --> Session
  end
  TR --> TS
  DR --> DS
  TS --> Repo
  DS --> Repo
  Session --> DB[(SQLite)]
  Gemini --> External[Gemini API]
```

Category mapping is small and internal to TicketRepository; no CategoryRepository is needed. Services receive DTO snapshots and repository methods, not ORM sessions. Adapters cannot access DB. Controllers translate HTTP DTOs only; centralized handlers normalize safe errors.

## Structure and responsibilities

```text
backend/app/
  main.py                 factory, lifespan, handlers, CORS, canonical spec
  config.py               Settings from process env, mock default
  database.py             engine/session, FK pragma, init/seed
  errors.py               safe AppError
  controllers/{tickets,dashboard}.py
  controllers/dependencies.py   request-scoped services/session
  services/{tickets,dashboard}.py
  services/ai/classifiers.py    Protocol, result, mock, Gemini adapter
  repositories/tickets.py      ORM access, category mapping, atomic writes
  models/entities.py           Category, Ticket
  schemas/tickets.py           enums, Create/Patch/Read/Stats DTOs
backend/tests/{unit,integration}/ + conftest.py
frontend/src/
  components/layout/Layout.tsx
  components/layout/Toast.tsx   success notifications + fixed-message flash
  components/tickets/TicketForm.tsx
  pages/{DashboardPage,TicketListPage,TicketDetailPage}.tsx
  services/api.ts          one configurable API base, typed functions
  services/ticketId.ts     exact decimal IDs at the JSON/route boundary
  hooks/useResource.ts    reusable cancellable read loading/retry/focus refresh
  types/ticket.ts
  styles/app.css
  App.tsx + main.tsx
```

Minor baseline refinements: related ORM/DTO/adapter classes share files; dependencies/errors modules added for small cross-cutting behavior. useResource is now needed by all3 pages to share read loading/cancellation/retry; no empty directory, BaseRepository or speculative abstraction. Category codes fixed.

## Transactions and trust boundaries

- One session per HTTP request; close/rollback in dependency finally. Repositories commit writes and rollback on exceptions.
- Classification: get immutable DTO snapshot → rollback read transaction → invoke provider without DB transaction → validate strict result → conditional UPDATE WHERE id AND updated_at → commit. Zero affected rows => read latest: 404 if deleted, 409 otherwise. No write transaction spans AI network. Source only comes from configured adapter.
- DTOs reject extra fields; summary/metadata cannot be supplied by user. Text edits invalidate metadata; AI cannot change status.
- Gemini: default mock, require key AND model when explicitly selected, finite timeout; AI_MAX_ATTEMPTS default1, opt-in2 for transient transport failures (including timeout) and HTTP429/500/502/503/504, short bounded backoff. No tool config; Ticket passed as JSON user data, instruction stored separately. Timeout rounds up to at least1ms so tiny positive values cannot disable SDK timeouts. Pin Developer API backend (`vertexai=False`) and HTTPS Gemini base URL so ambient SDK backend/base-URL environment variables cannot redirect this adapter. Safe502/503/504; no fallback.
- Provider response_schema is an explicit minimal Gemini Schema with required category/priority/summary and enum values. Strict Pydantic ClassificationResult is used only for local validation: deriving the provider schema from extra=forbid caused a real API rejection of additional_properties. Local extra-field/length/NUL validation remains enforced before persistence.
- SQLite bound ORM expressions; FK enabled for every connection. Local origin CORS only. Bind demo servers to 127.0.0.1.
- No auth; this is a local demo. Configuration is process env, no automatic credential-file access.

## OpenAPI strategy and design gate

docs/openapi.yaml is canonical OAS 3.0.3 and is served unchanged except x-ai-mode runtime metadata. Swagger uses /openapi.json. Validator and drift tests check route/method/operationId, schemas, query/path parameters, status codes and actual payloads. Do not change the version on an incompatible generated schema.

Design gate: requirements matrix reviewed against UI routes, seven operations, category FK model and tests before implementation. No scope or architecture deviation. Validation was pending at the original design gate; it subsequently passed in Phase 5 and final hardening (FINAL_REVIEW_REPORT.md).

## Module Enhancement contract compatibility

GET /tickets accepts optional q/category/sort/page/page_size. TicketService computes LIMIT/OFFSET; repository owns escaped LIKE predicates, category mapping, stable order and filtered count. With page or page_size, routers return pagination headers exposed through CORS; Ticket[] body/default unpaginated behavior unchanged. Controller does not issue SQL. No new endpoint or DB field.

Dashboard resolution/high-priority KPIs and status bars derive from unchanged Stats DTO in React. Toast/useResource are presentation helpers, not new product modules/services. AI retry policy stays in SDK adapter, never around DB writes; no retry on local result validation or auth/config errors. Original C1/C2/C3 dependencies remain valid.

## Portfolio hardening boundaries

C1/C2/C3 and backend 3-tier responsibilities remain unchanged. The SPA's existing
API client preserves signed-64 numeric JSON tokens as decimal strings internally.
JSON.parse source context enables lossless conversion; browsers without it support
safe IDs and reject unsafe IDs. No BigInt enters JSON requests. No endpoint, field
type, bound or pagination shape changes.

Owner approved SQLite AUTOINCREMENT for newly created Ticket tables only; this
storage detail stays inside the existing data layer. create_all never migrates
existing tables. See ID_MIGRATION_DECISION.md for the remaining data gate.
Evaluation, seed, scanning and CI scripts are development tools, not product
modules/services. Evaluation constructs the existing adapter without repositories
or real data; Gemini execution is explicitly gated.
