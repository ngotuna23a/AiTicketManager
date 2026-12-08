# v2.0.0 Offline MVP release decision - 2026-12-08

Owner accepted the offline release and **revoked all prior Live authorization**.
Claude Live remains **NOT VERIFIED**, actual requests0. Windows sandbox helper
startup blocked UI preflight; no key or adapter defect is established. Keep the
adapter/Budget Guard unchanged for a separately approved future version. No more
sandbox investigation, Live attempts, grants or provider probes in this release.
Historical preflight data below is preserved. [Release notes](V2_RELEASE_NOTES.md)
and [release evidence](V2_RELEASE_EVIDENCE.json) distinguish offline PASS from
Live/production NOT VERIFIED. Gate: V2.0 RELEASE COMPLETED - OWNER REVIEW GATE.

---
## Historical preflight checkpoints

# Approved Claude E2E - UI preflight blocked (2026-12-08)

**Overall: NOT VERIFIED. STOP at V2.0 FINAL RELEASE APPROVAL GATE.**
Exact approved/source SHA: `15f40270bd96c55b096baf589bdbec647fd16ff8`,
branch `feature/v2.0-customer-support`. Application source/tests/dependencies
remain frozen. No provider authentication failure or application defect is inferred.

## Remaining blocker and decision

Both supported UI entry points failed before a usable surface existed:
computer-use `@oai/sky` initialization and browser `cua.getState` each reported
kernel termination with `windows sandbox failed: helper_unknown_error: setup
refresh had errors`. This is the automation environment, not a Claude HTTP error.
The mandated customer/staff UI workflow cannot be performed with these tools.
No unsupported/custom UI driver or API-only substitute was introduced.

Stopped before credentials, Live DB/runtime/ports or grant creation. No ticket,
Classify click, SDK construction or provider dispatch. **Live application intents0,
physical sends0/1**. No retry, fallback, warmup, token/model/Admin API probe or
additional grant. Do not resume or start another remediation cycle automatically.
Recommend releasing **v2.0 Offline MVP**, retaining the adapter with **Claude Live
NOT VERIFIED**. A future run needs an available UI environment and explicit Owner
direction; no budget expansion or application change is proposed.

## Preflight and acceptance criteria

| Criterion | Result / evidence |
|---|---|
| Exact approved source | PASS: HEAD matches, no application/test/dependency/workflow drift; index empty |
| Official model/rates/billing assumptions | PASS documentary recheck; accepted1M whole-context input covers the billed format system prompt;1024 output includes thinking. No invoice hard-cap claim |
| Workspace Global and evidence freshness | PASS based on Owner's current dated Console attestation, not Admin API or independent re-observation. Storage United States differs from inference Global by default/any geo allowed. Previously reported expiry is later than this task date; actual credit/key entitlement was not probed. No duplicate screenshot required |
| Offline reservation/request/send guards | PASS67 tests12.18s: fake transports/synthetic fixtures, explicit550000 reservation/request1, exhausted/uncertain/concurrent/idempotent behavior, physical second-send denial and synthetic missing/conflicting credentials |
| UI runtime preflight | FAIL: Windows automation kernels unavailable before inventory or any UI action |
| Customer registration / ticket creation / staff login | NOT VERIFIED: not started |
| Live authentication / valid Category, Priority, Summary | NOT VERIFIED: no request |
| Source CLAUDE / classified_at / unchanged ticket status | NOT VERIFIED: no classified ticket |
| API to SQLite to UI consistency | NOT VERIFIED: no Live runtime/ticket |
| Reload and backend-restart persistence | NOT VERIFIED: not executed |
| Human review/edit without another AI request | NOT VERIFIED: no Live output to edit |
| Actual grant/reservation/settlement/usage ledger | NOT VERIFIED: no Live grant or ledger created; offline fixtures do not count as Live evidence |
| Returned token/cache/geography metadata | NOT VERIFIED: no provider response |
| Secret containment / cleanup | PASS: no real key/env read/load/copy/hash/change; no Owner DB/server access; no Live processes to stop |

Approved design limits remain model `claude-haiku-5-5`, input1,000,000/output1024,
effort low, timeout30s/retries0, reservation/cost cap550,000 microUSD, request1,
global cap5,000,000/usable4,000,000. Conservative bound502,560 microUSD is a
design calculation, **not this run's actual cost**. Actual HTTP status, provider
elapsed time, token usage, returned geography, invoice and settlement are N/A /
NOT VERIFIED, represented as null in evidence. No uncertain Live reservation exists.

[Model](https://platform.claude.com/docs/en/models/haiku-5-5/overview),
[pricing](https://platform.claude.com/docs/en/about-claude/pricing),
[whole-context/thinking semantics](https://platform.claude.com/docs/en/build-with-claude/context-windows)
and [format-prompt billing](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
were rechecked using public documentation only. No cache/tool/compaction/batch/
service-tier/US-only feature was enabled. Owner Console evidence is accepted as
applicable today; it does not prove runtime response geography or future settings.

## Evidence and cleanup

[Sanitized evidence](CLAUDE_E2E_EVIDENCE.json) `current_checkpoint` records this
attempt. Original root data and `checkpoint_history` preserve earlier blocked
bound and approved budget/Git delivery evidence. Ignored artifacts under
`artifacts/claude-live-e2e-20261208-owner2/` contain safe initial doc snapshots
and focused JUnit.67 tests finished with managed clients/engines closed. No Live
server/DB/grant/port was created; existing servers were not stopped. Owner private
template content remains unread and metadata is checked at final seal.

Hosted CI at the approved SHA previously passed265 backend/29 frontend and
93.69% coverage; this phase ran only the67 focused tests, not another full suite,
coverage measurement or browser smoke. No commit/push/merge/tag/release.

---
## Historical E2E and budget checkpoints - preserved below

# Current Claude E2E status - budget Git delivery checkpoint (2026-12-08)

**Claude Live: NOT VERIFIED. Actual provider requests:0.** No Live grant or
runtime/key load is authorized or created during this Git delivery.
**Workspace Global: PASS from Owner Console evidence**, not Admin API:
storage geo United States; inference Global by default, any geo allowed.
The Owner-reported image review is not independently repeated here. No original
Console image, Workspace ID or credential is retained in Git.

**Budget Guard: PASS within offline scope**,265 backend/29 frontend,
93.69% combined coverage. Owner accepted full-context1M/output1024,
estimated502,560 microUSD and one-request reservation550,000; global5m unchanged.
This supersedes the historical input-bound blocker below without claiming any
Live authentication/output/usage/persistence result. Reservation is not an
invoice hard cap. Source changes remain only those in the approved
[bound resolution](CLAUDE_BUDGET_BOUND_RESOLUTION.md).

Source-delivery commit `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260):265 backend,29 frontend,93.69% combined coverage, Ruff, TypeScript, build and secret scan. This documentation handoff changes no source/tests/dependencies. Final documentation HEAD is rechecked after publication; exact final SHA/run are supplied in the Owner handoff.

Stop at **FINAL BUDGET EXTERNAL REVIEW GATE**. Before Live: external review,
separate exact-source Live approval and refreshed account/config/rates/budget
preflight. No Admin API, Live request, grant, retry or fallback now.

---
## Historical blocked E2E attempt - preserved below

# Claude Haiku Live E2E — Preflight Blocked

Date:2026-12-08 (Asia/Bangkok). Exact approved/source HEAD:
`1c3ec1272d69c2f6a107c7a95f4f17c5aa327864`.
Overall: **NOT VERIFIED — stopped before Live at mandatory preflight**.
Current gate: **V2.0 Final Release Approval Gate**. No application change.

Owner approved at most1 request, claude-haiku-5-5,50,000 microUSD reservation/
cost limit, output1024, effort low, SDK timeout30s/retries0, no redirect/fallback/
warmup/probe. Approval explicitly required stopping before Live if pricing or
conservative token bounds could not be verified. This condition was applied.

## Preflight results

| Check | Result / evidence |
|---|---|
|Reviewed HEAD / application source |PASS: exact HEAD, no source/test/schema/workflow/dependency diff; existing local delivery notes retained |
|Model/config contract |PASS documentary/source check: exact Haiku ID, low effort,1024 output,30s HTTP timeout, retries0/fixed endpoint/no fallback |
|Current rates |PASS documentary comparison: static0.50/2.50 USD per MTok covers the published Haiku text tiers; not invoice verification |
|Structured-output request shape |PASS documentary/offline schema check; actual service acceptance NOT VERIFIED |
|Billable output units |PASS documentary check: max_tokens includes thinking+response; usage.output_tokens is the inclusive billing total |
|Conservative full input-token bound |NOT VERIFIED: full billed input including provider-added format instructions not quantitatively bounded by the inspected sources |
|Offline guard/regression tests |PASS60 tests8.82s with synthetic process variables/fake transports, no real key lookup |
|One-request50,000 grant |PASS isolated synthetic in-process test; second dispatch409, fake provider calls remain1 |
|Live runtime / key / grant |Not started/read/created, because mandatory preflight did not pass |

## Why the input-bound gate did not pass

The adapter limits serialized ticket bytes; Budget Guard separately assumes
INPUT_BOUND=32768 and OUTPUT_BOUND=1024. Those numbers produce a conditional
conservative estimate18,944 microUSD, below the50,000 reservation. This is valid
arithmetic **if** the input-token assumption holds; it is not measurement of this
request or proof of the full provider-side prompt bound. Byte length of ticket
text alone cannot verify all billable input.

The [structured-output documentation](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
states that an additional format system prompt is injected and billed. The
inspected section does not give a numeric maximum for that added input. The
[token-counting guide](https://platform.claude.com/docs/en/build-with-claude/token-counting)
describes estimated counts and possible variation; no token-count endpoint was
called, as additional provider probes were prohibited. This specific billed
format prompt is distinguished from other system-optimization tokens which the
guide says are not billed. No unverified characters/bytes-to-tokens rule was
promoted to a verified bound.

The [model overview](https://platform.claude.com/docs/en/models/haiku-5-5/overview),
[pricing table](https://platform.claude.com/docs/en/about-claude/pricing), and
[thinking cost controls](https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost)
were checked. Thinking output is included in max_tokens; effort is not a hard
token bound. These output controls do not establish the missing full input cap.
This is a missing verified precondition, **not** evidence that a small synthetic
ticket would actually exceed$0.05 or that Claude authentication would fail.
The existing verified-rates/bounds flags were not set for a real Live grant.

## Live observations (no attempt)

| Requested observation | Actual result |
|---|---|
|Physical Messages API requests |**0** |
|UI Classify clicks / Live intents |0 /0 |
|Model actually invoked |None |
|Provider HTTP status / elapsed |N/A, no request; not504/timeout |
|Authentication / real structured output |NOT VERIFIED |
|Input/output token usage |Unknown/not measured; not reported as zero usage |
|Estimated request cost / invoice cost |N/A /NOT VERIFIED; no Live usage to estimate |
|Live grant / reservation / ledger |Not created; no Live operation row or reservation |
|Category/priority/summary/source/time/status |NOT VERIFIED for Live |
|Live API→SQLite→UI / reload / backend restart |NOT VERIFIED |
|Live human review/edit |NOT VERIFIED |
|Retry/model switch/extra grant/probe |None |

## Offline evidence and isolation

The60 focused tests include physical second-send/different-host/method denial,
SDK explicit credential behavior, synthetic primary/legacy missing/conflict keys,
invalid output/cache handling, uncertain reservations, restart/idempotency and
concurrent budget admission. A separate new offline-only DB exercised a grant
with request_limit1, cost/reservation50,000. One fake classification settled
synthetic175 microUSD; a second key/current-version request returned409 with no
second fake call. This is **synthetic arithmetic**, not actual Claude usage/cost
or successful Live E2E. That DB/grant is never used for Live.

No Owner .env/key value was opened, loaded, printed, copied, hashed or changed.
Credential presence/conflict remains uninspected. Owner template contents
unread and metadata unchanged. No Owner DB or existing server was accessed or
stopped. No E2E API/UI/browser server was started; managed offline TestClient/
database engines closed. All persisted test data is synthetic under ignored
artifacts/claude-e2e-20261208-owner1/, outside the candidate documentation.
No dependency install, commit/push/merge/history/tag/release or source edit.

## Status and next gate

PASS: source/baseline, documentary model/rates/output/schema checks, offline
safety/grant tests, configuration containment and cleanup. No actual provider
failure was observed. NOT VERIFIED: mandatory full input bound and every Live
acceptance item above. Overall E2E remains NOT VERIFIED; no quota request consumed.

Offline MVP/external remediation PASS and hosted258 backend/29 frontend/93.60%
coverage remain valid; they are not relabelled as Live proof. A future continuation
needs a verified full-request input bound or a separately reviewed/approved change
to the risk/budget/preflight policy. This report does not authorize a probe,
implementation change or retry. Stop at **V2.0 Final Release Approval Gate**.
