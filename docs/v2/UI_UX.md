# Hosted UI verification update - 2026-12-10

Seven current screenshots and8 focused read-only Customer/Staff checks PASS through
existing headless Chrome/CDP, despite the native Windows browser-tool blocker.
Login, ticket/conversation views, Dashboard reload, Staff Admin-route denial and
logout verified;390px Customer view has no document overflow. Saved Mock results
were viewed without classification or data writes. ADMIN, mutation workflows,
full accessibility and production readiness were not reverified. Older statements
below describe their dated implementation/release checkpoints.
[Current screenshots](../screenshots/README.md) | [Test summary](../TEST_REPORT.md).

---

# V2.2 current IA / screen overlay

```text
ADMIN navigation:
  /admin -> existing DashboardPage
  /staff/tickets and /staff/tickets/:id -> existing Ticket pages
  /admin/accounts -> AccountManagement (one new screen)
CUSTOMER/STAFF entering /admin* -> Access denied; backend ADMIN-only independently
```

AccountManagement reuses layout/cards/filters/table/toasts: search by name/email,
role and active-state filters, stable paginated list (25 rows), create STAFF form
and per-row role/active Save changes. Every write carries expected_version.
Unchanged rows cannot save; in-flight controls disabled; conflicts require manual
reload. Loading, empty, safe error/retry and success feedback provided. Account
names/email render as React plain text with labeled controls and scrollable table.
Creation requires an explicit hidden15-128 character password; never persisted in
browser storage or returned by API. Successful creation clears password state.
Effective self changes clear session and require explicit login; final-admin
protection is server-side with a safe conflict message. No Account delete/reset,
new dashboard, HR screen, Live control or additional functional roadmap.
Browser/responsive/keyboard interaction is NOT VERIFIED in this session because
the existing Windows sandbox helper blocks automation; no sandbox fix attempted.

---
## Historical version design

# V2.1 current screen overlay

No new portal/routes. TicketList adds assigned staff and All/My tickets/Unassigned
filter for STAFF/ADMIN; CUSTOMER retains own-ticket scope. Admin My tickets means
literal assigned-to-self and is normally empty because only STAFF can be assigned.
TicketDetail shows assignee; unassigned STAFF can Claim, ADMIN selects active
STAFF/unassigned. The minimal lookup returns first100 active staff only.

Assigned STAFF/ADMIN get existing Edit/Classify controls. Everyone authorized to
read may inspect the paginated plain-text conversation. Own CUSTOMER, assigned
STAFF and ADMIN can send on non-resolved tickets. Composer disappears on RESOLVED;
sent messages have sender/time/body and no edit/delete controls. Refresh/Load next
messages are explicit GETs, not polling. Mutations share the existing busy state,
toasts, safe errors and manual reload on conflict; no automatic write retry.

React text escaping is tested through actual JSX server rendering with hostile
sender/body strings. Browser interaction/responsive/accessibility smoke remains
NOT VERIFIED: UI automation still fails at Windows sandbox helper initialization;
no sandbox repair or claim of a new browser smoke was made.

---
## Historical v2.0 UI and full-upgrade blueprint

# v2.0 implemented IA and screen hierarchy

```text
AuthPage: /login, /register
Session bootstrap: protected content hidden until refresh resolves
Customer: /customer/tickets, /customer/tickets/new, /customer/tickets/:id
Staff + ADMIN shared shell: /staff/tickets, /staff/tickets/:id, /staff/dashboard
Shared: access denied, not found, loading/empty/error, logout, toasts
```

Root/public aliases redirect by current server role. No Admin Portal, users page,
assignment selector or conversation composer. Existing TicketList/Detail/Form/
Dashboard/Layout reused with role-specific controls. CUSTOMER sees owned tickets
and status without edit/delete/classify; STAFF handles shared queue and labels/
status; ADMIN additionally edits request text/deletes. Backend is authoritative.

Header shows display name/role and sign out; Customer navigation omits Dashboard.
Forms have labels/autocomplete/limits, password hidden, no role picker or key
field. Refresh is coalesced per tab; access token only in memory. Old request
epochs cannot clear/retry/leak results into another login. Logout removes private
UI/cookies and cancels resource effects. Cross-tab logout broadcast clears memory;
simultaneous refresh rotation can require reauthentication (accepted fail-closed).

States: restore-session loading, ticket loading/empty/filtered-empty/read error,
inline validation/mutation error,409 reload conflict,401 sign-in,403 access denied,
404 foreign/missing ticket. No automatic mutation/classify retry. AI source and
human review are visible; paid mode warns content may leave app and needs Owner
approval/budget. Product does not ask for provider credentials.

Browser smoke verifies3 roles, Customer BOLA, EN/VI Mock, mobile360 without page
overflow, dashboard updates, delete confirmation and persistence after actual
backend restart. Synthetic screenshots are in ../screenshots/v2-*.png. Formal
WCAG audit/production access remain NOT VERIFIED; basic labels/focus/contrast and
existing keyboard semantics retained. Whole table may scroll horizontally.

---
## Archived full-upgrade IA/UI proposal — future pages are not implemented

# v2 Information Architecture and UI/UX

Proposed single React SPA; role-aware shells reuse current ticket and chart
components. Navigation visibility improves usability; backend RBAC is authoritative.

```text
Public
  /login                         email/password; generic failures
  /register                      CUSTOMER signup only
Authenticated (session bootstrap before protected content)
  /                              redirect by current server role
  /customer/tickets              own list, search/filter/sort/page
  /customer/tickets/new           title/description + validation
  /customer/tickets/:id           status, request, AI labels/summary, public thread
  /staff/tickets                 queue, assigned-to-me/unassigned filters
  /staff/tickets/:id              claim, assignment, workflow, AI review, thread
  /admin/dashboard               total/status/category/priority + resolution rate
  /admin/users                   accounts, role/active filters, create account
  /admin/users/:id                role/status changes; last-admin guard
  /admin/tickets                 same management queue/detail components
Shared
  access denied, not found, session expired, logout action
```

Admin detail uses `/admin/tickets/:id` with the shared ticket detail component.
Staff landing is the queue; customers never see staff counts/accounts. Admin
dashboard is organization-wide. No new standalone AI settings/billing portal;
budget grants are an Owner operation, with safe remaining-budget messaging in
the AI panel. No browser key entry field.

## Screen hierarchy and interactions

1. AppShell: accessible header, role navigation, identity, logout, main landmark,
   global live-region notifications. Bootstrap refresh skeleton hides protected
   content until session resolution; 401 redirects with same-origin return path.
2. Ticket list: heading and create/queue actions, labeled search, filters, sort,
   rows/cards, pagination. Preserve filters in URL; debounce reads, abort stale
   fetches, never retry mutations automatically. Mobile cards avoid horizontal
   scrolling. Counts come from the same authorized query as the data.
3. Ticket detail: request title/status/meta, public description, classification
   panel and chronological public conversation. Customer sees no management
   controls. Unassigned staff sees claim; assigned staff gets workflow, labels,
   explicit Classify and reply; admin also assignment/delete.
4. AI panel: mode/source/time and **suggested** labels, editable by authorized
   humans. Before paid action, show provider and that content is sent externally;
   server still requires an Owner grant. No claim of guaranteed accuracy. Spinner
   disables duplicate clicks; 504/502 shows safe error with no automatic retry or
   provider fallback. 409 prompts reload/review, never overwrites silently.
5. Conversation: author display name/role/time + escaped text; composer with
   counter and inline validation; preserve unsent text on recoverable errors.
   No internal/public switch, attachments or message edit/delete.
6. Admin accounts: accessible form for email/display name/initial password/role;
   do not expose passwords after creation. Role/deactivation confirmation shows
   session revocation consequence. Last-admin conflict is actionable. Staff
   assignment selector contains active STAFF only.
7. Dashboard: KPI cards, status/category/priority charts plus textual totals and
   resolution-rate definition. Empty data yields zero/empty states without NaN.

## Common states and accessibility acceptance

Every resource screen has loading, no-data, filtered-empty and retryable read
error states. Forms show field errors plus a focused error summary; successful
CRUD invalidates affected list/detail/dashboard caches. Re-fetch on navigation
and after successful writes; no WebSockets required. Paginate messages oldest
first by immutable increasing ID with bounded cursor; lists stable tie-break by ID.

Target WCAG 2.2 AA basics: visible keyboard focus, explicit labels, keyboard
dialog focus/return and Escape, adequate contrast, icons with accessible names,
status/priority text in addition to color, reduced motion, `aria-live` feedback,
chart text alternatives. Verify 360px, 768px and desktop; no formal conformance
claim until tested. Delete requires explicit ticket-title confirmation.

Logout clears in-memory access token and cached private resources, cancels
requests, revokes session and clears refresh/CSRF cookies. Refresh is single-flight
per tab; coordinate cross-tab logout/refresh where practical. A rotation race
fails closed to reauthentication, not a reusable old refresh token.
