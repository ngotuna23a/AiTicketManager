# Database design

```mermaid
erDiagram
  categories |o..o{ tickets : categorizes
  categories {
    integer id PK
    string code UK
    string name
  }
  tickets {
    integer id PK
    string title
    text description
    string status
    string priority
    integer category_id FK "nullable"
    string summary "nullable"
    string classification_source "nullable"
    datetime classified_at "nullable UTC"
    datetime created_at "UTC"
    datetime updated_at "UTC"
  }
```

| Table.field | Type / nullability | Constraint / meaning |
|---|---|---|
| categories.id | INTEGER NOT NULL | primary key |
| categories.code | VARCHAR(16) NOT NULL | UNIQUE; TECHNICAL/BILLING/ACCOUNT/OTHER |
| categories.name | VARCHAR(40) NOT NULL | display seed name |
| tickets.id | INTEGER NOT NULL | primary key, signed64; API accepts 1–9223372036854775807; AUTOINCREMENT in new DBs |
| tickets.title | VARCHAR(120) NOT NULL | trimmed 1–120, DB length check |
| tickets.description | TEXT NOT NULL | trimmed 1–2000, DB length check |
| tickets.status | VARCHAR(16) NOT NULL | CHECK OPEN/IN_PROGRESS/RESOLVED; app default OPEN |
| tickets.priority | VARCHAR(6) NOT NULL | CHECK LOW/MEDIUM/HIGH; app default MEDIUM |
| tickets.category_id | INTEGER NULL | FK categories.id; optional many-to-one; no cascade delete |
| tickets.summary | VARCHAR(300) NULL | trimmed 1–300 when present |
| tickets.classification_source | VARCHAR(6) NULL | CHECK MOCK/GEMINI |
| tickets.classified_at | DATETIME NULL | UTC, classification time |
| tickets.created_at | DATETIME NOT NULL | UTC, immutable |
| tickets.updated_at | DATETIME NOT NULL | UTC, refreshed each mutation, concurrency token |

SQLAlchemy datetime storage in SQLite is naive UTC; mapper reattaches timezone UTC for ISO API serialization. Source/summary/time are updated or invalidated together in service. Category API code is mapped internally to FK.

Initialization: lifespan creates schema via metadata.create_all, then INSERT OR IGNORE each fixed category code in one transaction. Seed is idempotent, contains no Tickets/PII. FK PRAGMA enabled on every connection and integration-tested. No migration framework for initial demo; future schema changes require an explicit migration decision, never deleting an Owner database.

No extra indexes for the small local dataset; PK and unique code indexes only. Default lists use created_at DESC,id DESC; optional oldest/updated/priority orders have id tie-breakers. Search uses escaped LIKE over title/description, category filtering uses the existing FK, optional pagination applies LIMIT/OFFSET and filtered COUNT. Stats aggregate GROUP BY status/priority, zero-fill in DashboardService. Tests use temporary file DB independent from local app database.

Module Enhancement adds no table/column/index/migration. EXPLAIN on an isolated2000-row fixture for status-filtered newest LIMIT10 shows SCAN tickets and USE TEMP B-TREE FOR ORDER BY. This documents the current plan, not a latency/production performance claim. No index added for24-row local demo without measured need; contains-search would still scan with ordinary text indexes. Re-evaluate composite sort/filter indexes against an actual larger workload before a future migration.

Portfolio hardening: Owner approved sqlite_autoincrement=True on Ticket for new
DBs. SQLite maintains sqlite_sequence; no application entity/column/index added.
Existing tables retain original DDL and ID reuse because create_all does not
migrate them. No Owner database rebuilt. Tests cover legacy DDL preservation and
new-DB nonreuse. See ID_MIGRATION_DECISION.md. AUTOINCREMENT prevents reuse of
committed generated IDs, not arbitrary manual SQL assignment or gaps in IDs.
