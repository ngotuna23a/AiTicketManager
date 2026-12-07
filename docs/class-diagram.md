# Backend UML class diagram

Portfolio note: Ticket/TicketRead.id remain Python int and HTTP numeric signed-64.
Only the frontend Ticket view model uses string IDs via ticketId.ts. Ticket's
SQLite table enables AUTOINCREMENT for new databases; existing DDL is preserved.

```mermaid
classDiagram
  class Category {
    +int id
    +str code
    +str name
  }
  class Ticket {
    +int id
    +str title
    +str description
    +str status
    +str priority
    +int? category_id
    +str? summary
    +str? classification_source
    +datetime? classified_at
    +datetime created_at
    +datetime updated_at
  }
  class TicketCreate {
    +str title
    +str description
  }
  class TicketPatch {
    +str? title
    +str? description
    +Status? status
    +Priority? priority
    +CategoryCode? category
  }
  class TicketRead {
    +int id
    +str title
    +str description
    +Status status
    +Priority priority
    +CategoryCode? category
    +str? summary
    +str? classification_source
    +datetime? classified_at
    +datetime created_at
    +datetime updated_at
  }
  class Stats {
    +int total
    +StatusCounts by_status
    +PriorityCounts by_priority
  }
  class StatusCounts {
    +int OPEN
    +int IN_PROGRESS
    +int RESOLVED
  }
  class PriorityCounts {
    +int LOW
    +int MEDIUM
    +int HIGH
  }
  class TicketRouter {
    <<module>>
    +create_ticket(TicketCreate) TicketRead
    +list_tickets(status,priority,q,category,sort,page,page_size) list~TicketRead~
    +get_ticket(id) TicketRead
    +update_ticket(id,TicketPatch) TicketRead
    +delete_ticket(id) Response
    +classify_ticket(id) TicketRead
  }
  class DashboardRouter {
    <<module>>
    +dashboard_stats() Stats
  }
  class TicketService {
    +TicketRepository repo
    +AIClassifier classifier
    +create(TicketCreate) TicketRead
    +list(status,priority,q,category,sort,page,page_size) list~TicketRead~
    +count(status,priority,q,category) int
    +get(id) TicketRead
    +update(id,TicketPatch) TicketRead
    +delete(id) None
    +classify(id) TicketRead
  }
  class DashboardService {
    +stats() Stats
  }
  class TicketRepository {
    +Session session
    +create(data) TicketRead
    +list(status,priority,q,category,sort,offset,limit) list~TicketRead~
    +count(status,priority,q,category) int
    +filters(status,priority,q,category) list
    +get(id) TicketRead?
    +update(id,data) TicketRead?
    +delete(id) bool
    +release_read() None
    +apply_classification(snapshot,result,source) TicketRead
    +counts() tuple
  }
  class AIClassifier {
    <<Protocol>>
    +str source
    +classify(title,description) dict
  }
  class ClassificationResult {
    +CategoryCode category
    +Priority priority
    +str summary
  }
  class MockClassifier {
    +str source = MOCK
    +classify(title,description) dict
  }
  class GeminiClassifier {
    +str source = GEMINI
    +classify(title,description) dict
  }
  class UnavailableClassifier {
    +str source = UNAVAILABLE
    +classify(title,description) dict
  }
  Category "0..1" <-- "0..*" Ticket : category FK
  TicketRouter ..> TicketCreate
  TicketRouter ..> TicketPatch
  TicketRouter ..> TicketService
  DashboardRouter ..> DashboardService
  TicketService --> TicketRepository
  DashboardService --> TicketRepository
  DashboardService ..> Stats
  Stats *-- StatusCounts
  Stats *-- PriorityCounts
  TicketRepository ..> Ticket
  TicketRepository ..> Category
  TicketRepository ..> TicketRead
  TicketService --> AIClassifier
  TicketService ..> ClassificationResult
  MockClassifier ..|> AIClassifier
  GeminiClassifier ..|> AIClassifier
  UnavailableClassifier ..|> AIClassifier
```

TicketPatch optional attributes represent omission in Python; explicit null is permitted only for category and validated separately. Services use immutable-in-practice DTO snapshots; no generic repository or controller class is introduced.

SortOrder is the string enum newest/oldest/priority/updated. List DTO/body remains TicketRead[]; only the frontend TicketPage wrapper combines that array with pagination headers. Config Settings adds ai_max_attempts (default1, supported1/2) consumed by GeminiClassifier; no persistence model changes. Dashboard count DTOs unchanged; frontend derives extra KPIs.
