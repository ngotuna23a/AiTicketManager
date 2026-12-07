# Phase 2 — IA, screens, wireframes and UX

Portfolio hardening preserves the same IA, hierarchy, screens and controls.
Decimal route/list IDs remain exact across adjacent signed-64 records. Unsupported
browser parsing shows a retry/current-browser error; invalid signed-64 routes use
the existing Page not found screen. No new screen or navigation level added.

## 1. Information Architecture

- Dashboard: total workload, status distribution, priority distribution, links to Tickets.
- Tickets: title/status/priority/category/created time; filters; embedded Create form.
- Ticket Detail: full text, state/priority/category, last classification summary/source/time; embedded Edit form; Classify/Delete actions.
- Shared: navigation, page heading, feedback messages. No separate create/edit route.

## 2. Screen hierarchy

```mermaid
flowchart TD
  Dashboard["Dashboard /"] --> List["Ticket List /tickets"]
  Dashboard --> Filtered["/tickets?status=OPEN or priority=HIGH"]
  Filtered --> Detail["Ticket Detail /tickets/:id"]
  List --> Detail
  List --> Create[Embedded Create form]
  Create -->|201| Detail
  Detail --> Edit[Embedded Edit form]
  Edit -->|save or cancel| Detail
  Detail --> Confirm[Native Delete confirmation]
  Confirm -->|confirm and 204| List
  Confirm -->|cancel| Detail
  Detail -->|back| List
```

Entry: direct deep links supported by Vite SPA fallback; browser back/forward supported. Navigation uses normal anchors for simplicity. Query filters persist in URL.

## 3. Low-fidelity wireframes

Dashboard `/`:

```text
+----------------------------------------------------+
| Desk / AI Ticket Management    Dashboard | Tickets  |
| WORKSPACE OVERVIEW                                  |
| Support dashboard                     View tickets |
| [ Total tickets ] [ Open ] [ In progress ] [Resolved]|
| Priority breakdown                                 |
| [ Low count ] [ Medium count ] [ High count ]        |
| Local demo / classification only on request         |
+----------------------------------------------------+
```

Ticket List `/tickets`:

```text
| Tickets                              + Create ticket |
| Status [All v] Priority [All v]                       |
| Title link        Status     Priority  Category  Date |
| Example request   OPEN       MEDIUM    —         Date |
| [Embedded create form, when open]                     |
| Title [                         ]                     |
| Description [                   ] [Create] [Cancel]  |
```

Ticket Detail `/tickets/:id`:

```text
| Back to tickets                                      |
| #id  Title                          [Edit] [Delete]   |
| Status / Priority / Category                         |
| Description (preserve line breaks)                   |
| AI classification                                   |
| Backend mode: Mock/Demo or Gemini                    |
| External-provider notice if Gemini                   |
| Summary or No classification yet      [Classify]     |
| Last source / classified at / updated at              |
| Embedded edit form with labelled selects and text    |
```

State coverage:

| Screen | Loading | Empty | Error | Success |
|---|---|---|---|---|
| Dashboard | text status while fetching | all counters zero, create link | alert + Retry | counters + links |
| List | loading status | No tickets match + Create | alert + Retry, preserve filters | rows; create navigates to detail |
| Detail | loading status | 404 message/back link | safe alert + Retry; AI errors retain ticket | saved/classified feedback, refreshed values |
| Create/Edit | button Saving… | required field hints | field constraints + safe API message | created navigation/saved detail |

## 4. UI/UX specification

- Light slate workspace, white cards, navy headings, teal primary controls; simple CSS, no UI library or animation dependency.
- System font, body >=16px, 8px spacing unit, content max width 1120px, cards with 16–24px padding. Strong visible focus outlines.
- Status/priority use text badges plus color; never color alone. Labels are human-readable but values retain API enums.
- Semantic header/nav/main, one h1, labelled input/select/textarea, aria-live feedback, role=alert for failures. Native buttons/anchors/select and native confirm provide keyboard behavior.
- Native required/maxLength plus trim checks. Errors do not clear form values. Disable submit and detail mutations during pending actions. Retry allowed after failure.
- Detail reads mode from backend `/openapi.json` x-ai-mode before enabling Classify. Unknown mode => classification disabled and retry available. Summary provenance uses persisted classification_source; Gemini notice states Ticket content may be sent outside the app.
- At <=700px navigation wraps, cards stack, table scrolls horizontally and forms use one column. No tiny icon-only controls.
- Delete confirmation includes record context; cancel does not call API. No custom modal needed.
- Demo uses synthetic data only. Displayed mock output explicitly says Mock/Demo; no claim of real AI quality.
- API/storage timestamps are UTC; browser date/time labels use the viewer's locale/timezone.

## Module Enhancement revision

Same IA and3 routes. Ticket List now has a search box and status/priority/category/sort/page-size controls, matching count,10-row default table and Previous/Next pager. Applying filters resets page; paging preserves URL query. Out-of-range page offers First page recovery. Default API callers still receive an unpaginated array.

```text
Tickets                         [Refresh] [+ Create]
[Search title/description              ] [Status] [Priority]
[Category] [Sort by] [Rows per page] [Apply filters] Reset
N matching tickets                            1-10 shown
Ticket | Status | Priority | Category | Created
[Previous]                  Page 1 of 3           [Next]
```

Dashboard keeps four counters, adds resolution-rate/high-priority insight cards and labelled status progress bars, then priority breakdown. Rate0% for empty dataset; high priority includes resolved tickets and links to priority=HIGH list. Shared loading hook refreshes Dashboard/List on visible focus and cancels stale reads; explicit Refresh remains available. Detail disables focus refresh while editing and keeps independent Ticket/provider errors.

Success toasts appear bottom-right with role=status/polite live region, dismiss button and6.5s expiry; initiating a new action clears stale success. Create/delete fixed notices survive page navigation via sessionStorage; never store Ticket text/provider data. Validation/provider errors remain inline. Native delete confirmation retained. Mobile controls use two columns, table has its own keyboard-focusable horizontal scroll region with hint and readable minimum title width. Focus ring and text badges remain; no chart/toast/router dependency.
