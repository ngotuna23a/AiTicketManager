# Sequence diagrams

## Create Ticket

```mermaid
sequenceDiagram
  actor Staff
  participant UI as TicketListPage/TicketForm
  participant HTTP as TicketRouter
  participant S as TicketService
  participant R as TicketRepository
  participant DB as SQLite
  Staff->>UI: Submit title and description
  UI->>HTTP: POST /tickets
  alt Invalid DTO
    HTTP-->>UI: 422 safe validation error
  else Valid DTO
    HTTP->>S: create(TicketCreate)
    S->>R: create(default fields + text)
    R->>DB: INSERT and COMMIT
    DB-->>R: persisted row
    R-->>S: TicketRead
    S-->>HTTP: TicketRead
    HTTP-->>UI: 201 Ticket
    UI-->>Staff: Navigate detail, no AI call
  end
```

## Classify Ticket

```mermaid
sequenceDiagram
  participant UI as TicketDetailPage
  participant HTTP as TicketRouter
  participant S as TicketService
  participant R as TicketRepository
  participant DB as SQLite
  participant AI as AIClassifier
  UI->>HTTP: POST /tickets/{id}/classify
  HTTP->>S: classify(id)
  S->>R: get(id)
  R->>DB: SELECT
  R-->>S: TicketRead snapshot or None
  alt Not found
    S-->>HTTP: AppError 404
    HTTP-->>UI: 404 safe error
  else Found
    S->>R: release_read()
    R->>DB: ROLLBACK read transaction
    S->>AI: classify(title, description)
    Note over AI: Default1 SDK attempt, opt-in2 for transient statuses; no DB write during retry
    alt Timeout / unavailable / invalid response
      AI-->>S: error or invalid output
      S-->>HTTP: 504 / 503 / 502, no write
      HTTP-->>UI: Keep current Ticket, allow retry
    else Validated ClassificationResult
      AI-->>S: structured data
      S->>S: validate enums, keys, summary
      S->>R: apply_classification(snapshot,result,source)
      R->>DB: UPDATE WHERE id AND updated_at
      alt Deleted or stale
        R->>DB: ROLLBACK and SELECT latest
        R-->>HTTP: AppError 404 or 409 via service
        HTTP-->>UI: Safe error, no overwrite
      else Unchanged snapshot
        R->>DB: COMMIT
        R-->>S: TicketRead
        S-->>HTTP: TicketRead
        HTTP-->>UI: 200, result/source/time, same status
      end
    end
  end
```

## Dashboard stats

```mermaid
sequenceDiagram
  participant UI as DashboardPage
  participant HTTP as DashboardRouter
  participant S as DashboardService
  participant R as TicketRepository
  participant DB as SQLite
  UI->>HTTP: GET /dashboard/stats
  HTTP->>S: stats()
  S->>R: counts()
  R->>DB: GROUP BY status and priority in read transaction
  DB-->>R: grouped counts
  R-->>S: status/priority counts
  S->>S: zero-fill all enum keys, derive total
  S-->>HTTP: Stats
  HTTP-->>UI: 200 total/by_status/by_priority
  UI->>UI: Derive resolution rate/high priority and render status bars
```

## Search / sort / optional pagination (Module Enhancement)

```mermaid
sequenceDiagram
  participant UI as TicketListPage
  participant HTTP as TicketRouter
  participant S as TicketService
  participant R as TicketRepository
  participant DB as SQLite
  UI->>HTTP: GET /tickets?q=invoice&page=1&page_size=10
  alt Invalid query
    HTTP-->>UI: 422 safe validation error
  else Valid query
    HTTP->>S: list(filters,sort,page,page_size)
    S->>R: list(filters,sort,offset,limit)
    R->>DB: Bound predicates + stable ORDER BY + LIMIT/OFFSET
    DB-->>R: Matching page
    R-->>S: TicketRead[]
    S-->>HTTP: TicketRead[]
    opt Pagination requested
      HTTP->>S: count(filters)
      S->>R: count(filters)
      R->>DB: COUNT with identical predicates
      DB-->>HTTP: Filtered total via repository/service
    end
    HTTP-->>UI: 200 Ticket[] + pagination headers when requested
    UI->>UI: Render matching total and URL-preserving pager
  end
```

## Exact identifier boundary (Portfolio Hardening)

```mermaid
sequenceDiagram
  participant UI as TicketListPage / TicketDetailPage
  participant Client as api.ts + ticketId.ts
  participant API as Existing TicketRouter
  UI->>Client: Read numeric signed-64 JSON response
  Client->>Client: Preserve original id token as decimal string
  alt Source context unavailable and ID unsafe
    Client-->>UI: Safe browser error; no rounded mutation
  else Exact identifier available
    Client-->>UI: Ticket view model with exact string id
    UI->>Client: Detail / PATCH / classify / DELETE with string id
    Client->>Client: Validate positive signed-64 decimal
    Client->>API: Same existing endpoint with exact decimal path
    API-->>Client: Numeric JSON Ticket or unchanged safe error / 204
  end
```

New databases allocate nonreused Ticket IDs inside the existing SQLite insert.
Legacy DBs retain old allocation until a separately approved migration.
