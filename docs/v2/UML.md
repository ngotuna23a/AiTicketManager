# V2.2 account class / sequence overlay

```mermaid
classDiagram
  AccountController --> AuthService
  AuthService --> AuthRepository
  AuthRepository --> User
  AuthRepository --> AuthSession
  class AuthService {
    require_admin(actor)
    accounts(actor, filters)
    create_staff(actor, Register)
    update_account(actor, id, AccountPatch)
  }
  class AuthRepository {
    accounts(filters)
    active_admin_count()
    update_account(id, version, changes, stamp, epoch)
  }
```

```mermaid
sequenceDiagram
  participant UI as Accounts screen
  participant C as AccountController
  participant S as AuthService
  participant DB as AuthRepository / SQLite
  UI->>C: PATCH canonical ID + role/active + expected_version
  C->>S: Validated DTO and authenticated actor
  S->>DB: BEGIN IMMEDIATE; recheck ADMIN/session
  S->>DB: Read target/version; count active ADMIN if removal
  alt Allowed effective change
    S->>DB: CAS user/version and revoke all target sessions
    S->>DB: COMMIT together
    C-->>UI: UserRead without secrets
    Note over UI: Self change clears session; explicit login required
  else Stale / final-admin / denied
    S->>DB: ROLLBACK
    C-->>UI: Safe401/403/404/409
  end
```
No-op returns unchanged version without revocation. Creation reuses explicit
Argon2id hashing outside lock, then rechecks ADMIN under lock and inserts STAFF.

---
## Historical version design

# V2.1 implemented workflow sequences

TicketService adds assign/messages/send_message/require_manager; TicketRepository
adds active_staff/messages/add_message and assignee filter/join. TicketMessage
belongs to Ticket and sender User; Ticket has nullable assignee User. Existing
three-tier classes are reused; no extra architecture/module boundary.

```mermaid
sequenceDiagram
  participant UI as Ticket Detail
  participant C as Ticket controller
  participant S as TicketService
  participant DB as Repository / SQLite
  UI->>C: PUT assignment or POST message + expected_version
  C->>S: Validated DTO + authenticated actor
  S->>DB: BEGIN IMMEDIATE
  S->>DB: Recheck active actor, ownership, assignee, version/status
  alt Authorized and current
    S->>DB: CAS ticket version + assignee OR insert message
    S->>DB: COMMIT together
    C-->>UI: New ticket/version and optional immutable message
  else Invalid role, stale version or resolved thread
    S->>DB: ROLLBACK
    C-->>UI: Safe403/404/409/422
  end
```

AI assignment rechecks wrap the existing reserve/dispatch/result sequence, with
no automatic retry/fallback. Migration uses explicit BEGIN IMMEDIATE around
additive DDL and revision changes; tested fault injection rolls back all changes.

---
## Historical v2.0 UML and archived blueprint

# v2.0 implemented class and sequence mapping

```mermaid
classDiagram
  class AuthController
  class TicketController
  class AuthService {
    register(data, ip)
    login(data, ip)
    refresh(token, csrf)
    logout(token, csrf)
    current(accessToken)
    recheck(actor)
  }
  class TicketService {
    list(actor, query)
    create(actor, data)
    update(actor, id, patch)
    delete(actor, id, version)
    classify(actor, id, version, key)
  }
  class BudgetGuard {
    replay(actor, key, hash, ticket)
    reserve(actor, key, hash, ticket, provider)
    dispatched(reservation, authorize)
    cancel_before_dispatch(reservation)
    settle(reservation, inputTokens, outputTokens)
    unknown(reservation)
  }
  class ClaudeClassifier {
    request(title, description) ProviderReply
  }
  class MockClassifier
  class AuthRepository
  class TicketRepository
  class BudgetRepository
  AuthController --> AuthService
  TicketController --> TicketService
  TicketService --> AuthService
  TicketService --> BudgetGuard
  TicketService --> ClaudeClassifier
  TicketService --> MockClassifier
  AuthService --> AuthRepository
  TicketService --> TicketRepository
  BudgetGuard --> BudgetRepository
```

```mermaid
sequenceDiagram
  actor U as Customer / Staff
  participant UI as React AuthSession
  participant A as AuthController / AuthService
  participant DB as AuthRepository / SQLite
  U->>UI: Sign in
  UI->>A: JSON credentials + exact Origin
  A->>DB: IP-first throttle; Argon2 verify; session + refresh digest
  A-->>UI: In-memory access JWT + refresh/CSRF cookies
  Note over UI: Explicit login pins per-tab canonical user ID; notify peers
  UI->>A: Refresh with cookie + CSRF header + Origin
  A->>DB: Atomic consume and rotate
  alt replay
    A->>DB: Revoke family
    A-->>UI: 401 and clear cookies
  else valid
    A-->>UI: New access and rotated cookies
    UI->>UI: Match active/saved per-tab ID before accept
    Note over UI: Mismatch clears and requires explicit login; no pending retry
  end
  UI->>A: Logout
  A->>DB: Revoke session family
  A-->>UI: 204 and clear cookies
  Note over UI: Session epoch fences late responses; private views unmount
  Note over UI: Reload pin catches missed broadcasts; no token/email in storage
```

```mermaid
sequenceDiagram
  actor S as Staff / Admin
  participant T as TicketService
  participant R as Scoped repository
  participant B as BudgetGuard
  participant C as ClaudeClassifier
  S->>T: Classify(version, idempotency key)
  T->>R: Current actor + scoped snapshot
  T->>B: Require runtime approval + persisted verified grant; reserve atomically
  B->>R: Reauthorize before dispatch; no transaction held over network
  T->>C: Lazy key, fixed Haiku endpoint, one physical attempt
  alt timeout / unverified usage
    C-->>T: Sanitized failure
    T->>B: Keep reserve UNSETTLED; no retry
  else trusted usage/result
    C-->>T: Validated result or schema error + usage
    T->>B: Settle actual cost, even invalid output
    T->>R: Recheck actor and CAS original ticket version
    R-->>S: Updated ticket or safe conflict; no stale write
  end
```

Mock takes the same authorization/CAS path without key/network/cost. Customer
creation uses owner from verified actor and never classifies automatically.
Assignment/conversation/admin-management diagrams below are future backlog only.

---
## Archived full-upgrade UML proposal

# v2 Class and Sequence Design

Proposed responsibilities within 3-tier; value DTOs/models omitted where obvious.

```mermaid
classDiagram
  class AuthController {
    register(dto)
    login(dto)
    refresh(cookie, csrf)
    logout(cookie, csrf)
  }
  class TicketController {
    list(query, actor)
    create(dto, actor)
    patch(id, dto, actor)
    assign(id, dto, actor)
    classify(id, dto, key, actor)
  }
  class AuthService {
    authenticate(credentials)
    rotateRefresh(token)
    revokeSession(sessionId)
  }
  class TicketService {
    createOwned(actor, dto)
    updateScoped(actor, id, version, dto)
    addMessage(actor, id, version, body)
  }
  class AssignmentService {
    claimOrAssign(actor, id, version, assignee)
  }
  class ClassificationService {
    classifyScoped(actor, id, version, key)
  }
  class Classifier {
    <<interface>>
    classify(snapshot) ClassificationResult
  }
  class MockClassifier
  class GeminiClassifier
  class ClaudeClassifier
  class BudgetGuard {
    reserve(grant, requestHash)
    markDispatched(operation)
    settle(operation, usage)
    holdUnknown(operation)
  }
  class UserRepository {
    findActive(id)
    updateWithLastAdminGuard(dto)
  }
  class SessionRepository {
    rotateAtomic(digest)
    revokeFamily(id)
  }
  class TicketRepository {
    findScoped(actor, id)
    compareAndSwap(id, version, changes)
  }
  class BudgetRepository {
    reserveAtomic(operation)
    settleAtomic(operation)
  }
  AuthController --> AuthService
  AuthService --> UserRepository
  AuthService --> SessionRepository
  TicketController --> TicketService
  TicketController --> AssignmentService
  TicketController --> ClassificationService
  TicketService --> TicketRepository
  AssignmentService --> TicketRepository
  ClassificationService --> TicketRepository
  ClassificationService --> BudgetGuard
  ClassificationService --> Classifier
  Classifier <|.. MockClassifier
  Classifier <|.. GeminiClassifier
  Classifier <|.. ClaudeClassifier
  BudgetGuard --> BudgetRepository
```

## Login, refresh and logout

```mermaid
sequenceDiagram
  actor U as User
  participant UI as React SPA
  participant API as AuthController
  participant S as AuthService
  participant DB as Repositories / SQLite
  U->>UI: Submit credentials
  UI->>API: POST auth/login (JSON + exact Origin)
  API->>S: Validate + throttle + authenticate
  S->>DB: Load active user; verify Argon2id; create session/token digest
  S-->>API: Access JWT + opaque refresh + CSRF
  API-->>UI: Access DTO; HttpOnly refresh cookie; CSRF cookie
  Note over UI: Access token in memory only
  UI->>API: POST auth/refresh (cookie + Origin + CSRF header)
  API->>S: Rotate, once
  S->>DB: Atomic consume old digest / insert new digest
  alt reused/expired/revoked token
    S->>DB: Revoke family if replay
    API-->>UI: 401; clear session and private cache
  else valid
    API-->>UI: New access token and rotated cookies
  end
  UI->>API: POST auth/logout (cookie + Origin + CSRF)
  API->>S: Revoke family
  S->>DB: Mark session revoked
  API-->>UI: 204 + clear cookies
```

## Claim and public conversation

```mermaid
sequenceDiagram
  actor F as Staff
  participant UI
  participant C as TicketController
  participant S as AssignmentService / TicketService
  participant R as Scoped repository
  F->>UI: Claim unassigned ticket
  UI->>C: PUT assignment {expected_version, assignee_id=self}
  C->>S: Current authenticated actor
  S->>R: Check actor active STAFF; CAS unassigned + version
  alt concurrent claim / stale version
    R-->>C: Conflict
    C-->>UI: 409; refresh state
  else claimed
    R-->>UI: Ticket with incremented version
    F->>UI: Send public reply
    UI->>C: POST messages {expected_version, body}
    C->>S: Author from current actor
    S->>R: Atomic scope/status/version check + message + ticket version
    R-->>UI: Message + new ticket_version
    Note over UI: Invalidate detail/list/dashboard, no automatic retry
  end
```

## One-shot paid classification and persistence

```mermaid
sequenceDiagram
  actor F as Assigned Staff / Admin
  participant UI
  participant S as ClassificationService
  participant R as TicketRepository
  participant B as BudgetGuard / ledger
  participant H as ClaudeClassifier / SDK
  participant P as Claude Haiku 5.5 API
  F->>UI: Explicit Classify
  UI->>S: Auth + expected_version + Idempotency-Key
  S->>R: Authorize and snapshot ticket
  S->>B: Validate Owner grant; reserve atomically
  alt missing grant / unknown bound / exhausted budget
    B-->>UI: Safe denial; zero external attempts
  else admitted
    B->>B: Persist DISPATCHED before HTTP
    S->>H: Bounded untrusted text + fixed schema
    H->>P: One request; retries=0, timeout bounded
    alt timeout / unknown usage
      H-->>S: Sanitized failure
      S->>B: UNSETTLED; keep full reservation
      S-->>UI: 504/502; no retry/fallback
    else response received
      H-->>S: Usage + strict validated output or safe validation failure
      S->>B: Settle trusted spend even if result unusable
      S->>R: Recheck actor/session/assignment and CAS original version
      alt stale ticket / revoked permission / invalid output
        S-->>UI: 409/403/502; no classification write; spend retained
      else valid
        R-->>UI: Persisted labels/summary/source CLAUDE/time/new version
      end
    end
  end
```

Mock follows the same authorization/version/output checks without budget ledger
or network. Any later Gemini execution requires its own explicit Owner grant;
the old v1 failure does not create an automatic fallback path.
