# Requirements — Phase 1

## Goals, actor and scope

BG-01: Support Staff records and tracks support requests. BG-02: explicit AI classification suggests category/priority/summary. BG-03: database-derived counters show workload. One local demo operator; no production/multi-user claim.

In scope: CRUD, literal search, status/priority/category filters, stable sorting, optional server-side pagination, three screens, dashboard, deterministic mock and optional Gemini adapter. Out of scope: auth/RBAC, RAG, agents, email, files, streaming, jobs, deployment, containers, vector DB, complex audit logs. Module Enhancement Owner brief authorizes the additive query/UI changes; optional AI reasoning/resolution persistence is deferred without schema changes.

## User stories and acceptance (Given / When / Then)

| ID | Story | Acceptance criteria |
|---|---|---|
| US-01 | Record a support request | Given valid title/description, when POST /tickets, then 201, persisted trimmed text, OPEN/MEDIUM defaults, null category/summary/AI metadata, no AI call. Invalid/unknown/null fields => 422. |
| US-02 | Find requests to handle | Given zero or more records, GET /tickets returns200 Ticket[]; status/priority/category/q combine with AND. Default stays unpaginated newest-first (created_at DESC,id DESC). Optional sort newest/oldest/priority/updated has stable id tie-breaker. Literal title/description search trims q, max200/no NUL, escapes LIKE wildcards. Optional page/page_size return the same array plus X-Total-Count/X-Page/X-Page-Size. Either enables pagination with defaults1/10; page1..1000000,size1..100; out-of-range pages return[] with total. Invalid parameters =>422. |
| US-03 | Understand a request | Given an ID, when GET detail, then matching Ticket or 404; invalid/nonpositive ID => 422. |
| US-04 | Track progress | Given a Ticket, when PATCH allowed title/description/status/priority/category, then only supplied fields change. Omitted category retained; explicit null clears it. Empty payload, unknown fields, invalid enums/null nonnullable fields => 422. Missing ID => 404. Actual text changes clear summary/source/classified_at but retain category/priority unless supplied. |
| US-05 | Remove an unwanted request | Given detail, when Delete selected, then UI asks confirmation; cancellation sends nothing. Confirmation => DELETE 204 with no body; subsequent GET => 404. |
| US-06 | Classify on demand | Given a Ticket, when Classify clicked once, then disable duplicate actions, validate category/priority/nonblank summary <=300, persist output + source + UTC classified_at, preserve status. AI failure => safe error and unchanged record, retry available. Missing record 404; stale snapshot 409; upstream/invalid output 502; unavailable config/provider 503; timeout 504. No automatic fallback, create-triggered AI, tools, or live calls without Owner permission. |
| US-07 | See workload | Given empty/nonempty DB, when GET stats, then total/by_status/by_priority match DB, all enum keys present and counts nonnegative. Dashboard links to filters. |

## INVEST assessment (I / N / V / E / S / T)

Each row assesses all six properties; independence means an independently demonstrable behavior after shared setup, not absence of data dependencies.

| Story | I: dependencies | N: negotiable implementation | V: value | E: estimate | S: bounded size | T: evidence |
|---|---|---|---|---|---|---|
| 01 | schema + seed | embedded form | request capture | 30m | one create flow | create_defaults, input_validation |
| 02 | fixtures/01 | table/control styling | focus work | 50m enhancement | bounded search/filter/sort/page slice | test_filters_order, test_enhancements.py, browser paging/search |
| 03 | fixture/01 | detail layout | understand request | 15m | one read | detail_not_found |
| 04 | fixture/01 | form layout | progress control | 35m | five writable fields | patch_rules, invalidation |
| 05 | fixture/01 | native confirm | remove mistakes | 15m | one delete | delete_empty, UI smoke |
| 06 | fixture/01 + adapter | deterministic mock wording | triage assistance | 65m | synchronous classification only | classify_success/errors, stale/delete race, fake SDK |
| 07 | schema; fixture/01 for nonempty | counters layout | workload visibility | 25m | two dimensions | stats_empty/nonempty |

Estimates cover behavior-specific code; shared setup, design, UI, review and tests are separately budgeted in FEASIBILITY.md. US-06 fits one synchronous slice; no extra workflow is introduced.

## Business rules

BR-01: status OPEN/IN_PROGRESS/RESOLVED, any transition; priority LOW/MEDIUM/HIGH.
BR-02: categories TECHNICAL/BILLING/ACCOUNT/OTHER, seeded idempotently; optional category in tickets; no category CRUD.
BR-03: trim title/description, enforce 1–120/1–2000 characters. Summary is classification-only, trimmed 1–300. Reject invalid/extra fields and NUL characters (incompatible with SQLite text-length checks); invalid user text =>422, invalid AI summary =>502 before persistence.
BR-04: PATCH distinguishes omission/null; only category nullable. Text edits invalidate summary and classification metadata; manual category/priority edits retain classification metadata as historical provenance of summary (UI labels it as last classification).
BR-05: AI output is untrusted data. Validate before persistence, never alter status. updated_at guard protects concurrent edits/deletion.
BR-06: UTC ISO timestamps; no real customer data/PII in demos or logs.
BR-07: identifiers are positive signed 64-bit integers (SQLite PK range). Out-of-range IDs return 422 before database access; valid in-range missing IDs return 404.

Portfolio acceptance (US-03/04/05/06, same INVEST stories): exact signed-64 IDs must
identify the same record across list links, detail, PATCH, classify and DELETE.
Frontend decimal strings do not alter numeric JSON. A browser without lossless
JSON source support refuses unsafe IDs rather than rounding them. New databases
never reuse deleted Ticket IDs (Owner-approved SQLite AUTOINCREMENT). Existing
databases retain that limitation until separately migrated. Evidence:
integration/test_portfolio_ids.py, frontend/tests/ticketId.test.mjs and
scripts/portfolio_id_ui_smoke.py. No new story or module.

## Non-functional requirements

- NFR-01: offline mock after dependency install; no API key/network needed by app.
- NFR-02: loading/empty/error/success, explicit mode, external-provider notice, duplicate-action protection, keyboard labels, responsive layout.
- NFR-03: standardized safe errors; finite provider timeout; no raw exception, secret or provider payload output. Local configured CORS origin only.
- NFR-04: isolated tests, ORM bound parameters, SQLite FK ON, rollback on errors, no write transaction across AI network.
- NFR-05: canonical valid OpenAPI 3.0.3, drift checks, documentation matching code; no unsupported performance/security claims.

## Traceability and design gate

| Story | Screen | Endpoint | Service | Repository / model | Test |
|---|---|---|---|---|---|---|
| 01 | TicketListPage/TicketForm | POST /tickets | TicketService.create | TicketRepository.create / Ticket | integration/test_tickets.py::test_create_defaults, test_input_validation |
| 02 | TicketListPage | GET /tickets + optional headers | TicketService.list/count | TicketRepository.list/count/filters / Ticket,Category | integration/test_tickets.py::test_filters_order; integration/test_enhancements.py; scripts/enhancement_ui_smoke.py |
| 03 | TicketDetailPage | GET /tickets/{id} | TicketService.get | TicketRepository.get / Ticket | integration/test_tickets.py::test_detail_not_found, test_sqlite_identifier_bounds |
| 04 | TicketDetailPage/TicketForm | PATCH /tickets/{id} | TicketService.update | TicketRepository.update / Ticket,Category | integration/test_tickets.py::test_patch_rules; unit/test_services.py::test_service_invalidation |
| 05 | TicketDetailPage | DELETE /tickets/{id} | TicketService.delete | TicketRepository.delete / Ticket | integration/test_tickets.py::test_delete_empty; scripts/ui_smoke.py |
| 06 | TicketDetailPage | POST /tickets/{id}/classify | TicketService.classify / AIClassifier | TicketRepository.apply_classification / Ticket,Category | integration/test_tickets.py::test_classification_persistence, test_classification_error_unchanged, test_nul_ai_summary_preserves_classification; integration/test_concurrency.py; unit/test_gemini.py |
| 07 | DashboardPage | GET /dashboard/stats | DashboardService.stats | TicketRepository.counts / Ticket | integration/test_tickets.py::test_stats; unit/test_services.py::test_stats_zero_fill |

Design gate completed in Phase 3: all stories map consistently to screens, operations, services, repository/model and tests. Technical metadata uses existing /openapi.json with x-ai-mode. Runtime validation passed in Phase 5 and was rerun during final hardening; see FINAL_REVIEW_REPORT.md for the current result.

## Module Enhancement acceptance

- AC-M01: legacy callers without new query options receive identical array/default order. Pagination headers readable under configured local CORS. UI defaults10 rows, persists query state in URL and resets page when filters change.
- AC-M02: all9 valid status transitions remain allowed per BR-01, including reopening/direct resolve. Invalid enum rejected422; no new workflow restriction introduced.
- AC-M03: resolution rate is RESOLVED/total (empty0%), high-priority KPI includes HIGH across all statuses, bars show textual DB counts. Dashboard/list reload on navigation/Refresh/visible focus; aborted stale reads cannot replace current data.
- AC-M04: success toasts for create/edit/classify/delete, dismissible and polite; errors stay inline/retryable. Only fixed success messages in sessionStorage. Deleted-Ticket reload clears old details/actions; detail editing does not auto-refresh on focus.
- AC-M05: AI_MAX_ATTEMPTS defaults1, optionally2; retry transient transport failures (including timeout) and HTTP429/500/502/503/504, short bounded backoff, per-attempt timeout unchanged. No automatic Gemini→Mock fallback; retain last saved data on failure and allow explicit retry/configuration. Fake tests exercise retries and instruction/data boundary, no live prompt-injection resistance claim.
- AC-M06: staff may edit category/priority after AI, summary/source remain classification-controlled. Reasoning/suggested resolution deferred; no fake explanations or schema migration.
