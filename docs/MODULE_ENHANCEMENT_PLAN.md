# Module Enhancement & Product Polish — Assessment and Design

Date: 2026-12-06. Recommendation: **GO WITH CONDITIONS**. Owner's new brief authorizes targeted enhancements to the same three modules and supersedes the original no-pagination limitation. Four-hour target; no new module, stack, DB table/column, credential edit, Live API or publication.

## 1. Current-state evidence

- Read AGENTS, original PLAN, README, PROGRESS/HANDOFF and design documents. Git main, unborn HEAD; all project files uncommitted. Preserve Owner's24 demo records and all actual .env/credentials.
- Current source baseline: **44 automated tests PASS in3.01s** (the brief's41 refers to an earlier snapshot). Retain all44 existing regression cases.
- Real API8000:7 operations, MOCK,24 Tickets; status10/8/6 and priority6/12/6. Search/page query parameters currently ignored. Existing UI renders24 rows, only status/priority filters; browser assessment is read-only.
- Working: CRUD, native delete confirmation, strict DTO/error envelope, PATCH category/priority editing, AI structured result/source, timeout/one SDK attempt, no fallback, stale/deletion guard, mock independence, DB stats, responsive CSS.
- Missing/high value: search/sort/category filter/server-side pagination; resolution/high-priority KPIs and visible distributions; success feedback across navigation. Potential UI bug: reloading a deleted Ticket can leave stale detail and controls; fix without changing API.
- Gemini has a historical limited live-adapter PASS, but this task performs **no Live API**; fake/MockTransport tests only.

## 2. Impact / Effort / Risk and selection

| Item | Impact | Effort | Risk | Decision |
|---|---|---:|---|---|
| Search + sort + optional pagination + category filter | High | 50m | Medium, additive contract | Implement preserving default Ticket[] behavior |
| Existing status transitions | Medium | 10m | High if new restrictions | Preserve original any-valid-status policy; explicitly test all transitions, reject invalid enums |
| Delete/input/error behavior | High | 15m | Low | Retain working confirm/validation; fix stale404 and loading races |
| Dashboard resolution/high-priority + accessible bars | High | 25m | Low, derive existing stats | Implement with CSS/native progress; no chart dependency/API response change |
| Toasts + consistent forms/states/responsive controls | High | 30m | Low | Shared presentation component, safe fixed flash messages across navigation |
| AI bounded retries + injection boundary | High | 20m | Medium | Default1 attempt, opt-in max2 via process config, transient codes only; strict fake/offline tests |
| AI human review / fallback | High | 5m | Low | Existing manual category/priority editing retained; saved result survives failure, explicit Mock mode only |
| Reasoning / suggested resolution persistence | Medium | 45m+ | High, DB/API migration | DEFER optional item; do not fabricate AI reasoning in UI or silently add columns |
| New database indexes | Low at24 rows | 10m assessment | Medium on Owner DB | Inspect query plan on isolated fixture; add none without measured need |
| Regression/security/docs/review/fix | High | 60m | Low | Mandatory, max2 independent review rounds |

Target total:225m plus15m contingency. If over budget reduce cosmetic extras first, not compatibility/tests. No approval blocker for selected scope; schema-changing optional AI fields deferred explicitly.

## 3. Design gate — before implementation

### Ticket API (additive, OAS3.0.3)

Keep7 endpoints and existing JSON shapes. GET /tickets without new query parameters remains unpaginated Ticket[], newest-first, preserving status/priority semantics.

New optional query parameters:
- `q`: literal substring search in title/description, trimmed, max200, reject NUL. SQLite case-insensitive behavior is ASCII-oriented; no FTS/locale-search promise.
- `category`: existing category enum, AND with status/priority/search.
- `sort`: newest (default), oldest, priority (HIGH first), updated. Every order has an id tie-breaker.
- `page`:1–1,000,000; `page_size`:1–100. If either supplied, use page1/size10 defaults for the other. Out-of-range page returns empty array with correct total, not404.
- Paginated responses add `X-Total-Count`, `X-Page`, `X-Page-Size`; expose these through local CORS. Body remains Ticket[]. Unpaginated calls need no total-count query/headers.

Controller validates HTTP parameters; TicketService computes pagination limits and forwards filter/sort; TicketRepository builds bound ORM predicates/count/order/LIMIT/OFFSET. SQL LIKE wildcards escaped so q searches literally. No BaseRepository or new service layer.

UI uses10 rows by default, URL-persisted search/filters/sort/page/page_size, preserves filters when paging, resets page on applying new search/filter, shows total and Previous/Next with accessible labels. Create navigation and detail routes unchanged.

### Status and human review

All nine valid status-to-status combinations remain allowed, including direct resolve and reopen; this is existing BR-01. Enum validation and regression cover it. Adding a restrictive workflow would be a business-rule change. AI still cannot change status or accept user-written summary/metadata; staff can edit category/priority after classification.

### AI robustness

AI_MAX_ATTEMPTS process setting defaults1, allowed1/2. SDK retries transient transport failures (including timeout) and HTTP429/500/502/503/504 with bounded <=1s backoff; no auth/input/schema retries, no fallback to Mock. Timeout remains per attempt >0..120s, so max2 attempts also bounds total transport wait. Preserve strict output validation and static system instruction/untrusted JSON user data. No claim that prompt injection can be eliminated; test attempted instructions cannot become tools/status/extra persisted fields.

### Dashboard / UI

Derive resolution rate from RESOLVED/total (empty0%) and high-priority count from existing by_priority.HIGH. Keep original counters and add linked insight cards/status bars with textual values/native progress for accessibility. Fresh fetch on navigation and Refresh; focus/visibility refresh can be added with cancellation if needed. No extra backend KPI fields.

Shared ToastProvider for success notices (aria-live polite, dismiss, finite duration); create/delete use sessionStorage with fixed messages only to survive full-page links. Errors stay inline with Retry, never depend on toast visibility. No customer/provider payload in storage. Basic CSS/mobile/focus labels retained. Fix404 detail reload to clear stale record, disable mutation during loading and cancel stale fetch results.

## 4. Verification / acceptance

| Requirement | Evidence planned |
|---|---|
| All44 regression cases | unchanged cases remain passing; run complete suite |
| Search/filter/sort/page compatibility | API default-body, literal wildcard/NUL, combined filters, stable sort, pages/bounds/headers/CORS tests |
| Status validation | all9 valid transitions + invalid enum422 |
| Dashboard | existing stats tests + browser derived rate/high count/bars/fresh CRUD |
| Retry/injection | fake SDK config/transient-only retries, invalid config503, strict output/no DB overwrite, untrusted text/no tools |
| UI | real Chrome mock-only search/filter/paging/sort/create/edit/delete/classify/error/mobile/toast smoke on isolated DB |
| Contract/design | OAS validator/drift, requirements/C4/ERD/UML/sequence synchronized |
| Technical/security | local advisory audit, secret-pattern scan excludes real credentials, EXPLAIN on temp DB; no unsupported performance claim |
| Independent review | exact snapshot, max2 rounds, fix Critical/High/Medium in scope and rerun relevant checks |

Final classification: PASS / FAIL / BLOCKED / NOT VERIFIED recorded in MODULE_ENHANCEMENT_REPORT.md. Stop at Final Owner Approval Gate.
