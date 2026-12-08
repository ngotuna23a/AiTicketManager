# Final budget Git delivery - Owner approval checkpoint (2026-12-08)

**Gate: FINAL BUDGET EXTERNAL REVIEW GATE.** Owner accepted GO WITH CONDITIONS
and approved publication on feature/v2.0-customer-support from exact parent
`1c3ec1272d69c2f6a107c7a95f4f17c5aa327864`. Main/tag stay
`26d650634441e91869551ad0a3845cab8bf63f91`. Implementation is frozen.

| Current status | Evidence / boundary |
|---|---|
| Workspace Global: PASS | Owner-provided Console evidence: workspace storage geo United States; inference Global by default, any geo allowed. These are different controls. Owner reports the image was reviewed by Owner and ChatGPT; it was not independently reobserved in this Git delivery and no Admin API was used. No Workspace ID, original image, key or personal information is committed. |
| Budget Guard: PASS offline | Input1,000,000/output1024, conservative estimated502,560 microUSD, approved single-request reservation550,000, global cap5,000,000/usable4,000,000. Existing265 backend/29 frontend tests and93.69% combined coverage; no implementation change during Git delivery. |
| Claude Live: NOT VERIFIED | Actual provider requests0; no key load, Live grant, authentication/output/usage/API-DB-UI verification. Approval here is Git delivery only. |
| Hosted CI: PASS | Source delivery `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9`; [run](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260).265 backend/29 frontend,93.69% combined, Ruff/typecheck/build/secret scan PASS. Final documentation HEAD is separately rechecked after publication. |

Source-delivery commit `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260):265 backend,29 frontend,93.69% combined coverage, Ruff, TypeScript, build and secret scan. This documentation handoff changes no source/tests/dependencies. Final documentation HEAD is rechecked after publication; exact final SHA/run are supplied in the Owner handoff.

The previously missing global condition is accepted PASS specifically from Owner
Console evidence, not Admin API verification or a wire-omission inference.
Recheck it before a separately approved Live execution; unknown/US still stops.
Do not create a key/workspace, change account config or create a Live grant now.
The550,000 reservation is not a provider invoice hard cap. Cache/geo surcharges,
external spend and account-specific billing limitations still apply as below.

Remaining gates before Live: external review of the published budget adjustment,
new exact-source one-request Live approval, current account/model/rates/expiry/
credit/geography preflight, then isolated synthetic runtime and explicit persisted
550,000 reservation/request1 grant only after that approval. No probe/retry/fallback.

---
## Historical offline resolution snapshot - retained unchanged below

# Claude budget bound resolution — 2026-12-08

Decision: **GO WITH CONDITIONS for the offline bound adjustment only.** Stop at
**Owner Final Budget & Live Approval Gate**. No Live permission is exercised in
this phase. Actual provider requests remain **0/1**, no Live grant is created,
and credentials/private configuration are not read.

Reviewed Git HEAD: `1c3ec1272d69c2f6a107c7a95f4f17c5aa327864`, branch
`feature/v2.0-customer-support`. The change below is local and uncommitted;
that reviewed HEAD does not include this adjustment. The earlier
[blocked E2E report](CLAUDE_E2E_REPORT.md) remains historical evidence.

## Official evidence and inference

Sources checked on 2026-12-08; only public documentation was accessed.

| Question | Evidence and conclusion |
|---|---|
| Context/input ceiling | [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) lists Haiku 5.5 at 1M tokens and includes system prompts, messages and generated output in context. Cached input subdivisions count too. The [official Google-hosted model specification](https://docs.cloud.google.com/gemini/platform/models/partner-models/claude/haiku-5-5) expresses the context as 1,000,000; this is corroboration, not a change of provider. |
| Injected format instructions | [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) says format instructions are an additional billed system prompt. Combining this with the context definition bounds them within the whole context, without estimating their individual overhead. Grammar-artifact caching is distinct from paid prompt-cache writes. |
| Thinking | The context documentation counts thinking inside `max_tokens`, billed as output. Thus the total output bound remains 1024, not 1024 plus another thinking allowance. Effort low is guidance, not the cost bound. |
| Rates and units | [Pricing](https://platform.claude.com/docs/en/about-claude/pricing) gives Haiku's higher prompt tier at $0.50/$2.50 per million input/output tokens. Using that tier for all tokens over-reserves shorter prompts. Prompt-cache writes and US geography can cost more; global geography is the default. |

This is a documented-model-limit argument for one ordinary Messages request,
not a measured prompt size, a token-count estimate, or an enforceable provider
invoice ceiling. Reserving 1M input **plus** 1024 output also over-approximates
the shared context capacity. No model-list, token-count or generation endpoint
was called to establish the argument.

## Arithmetic and mandatory assumptions

`ceil((1,000,000 × 0.50 + 1,024 × 2.50)) = 502,560 microUSD = $0.502560`.
The existing integer cost function rounds fractional microUSD upward.

Proposed future E2E grant: **550,000 microUSD ($0.55)** reservation and cost
limit, request limit **1**, leaving **47,440 microUSD** above the conservative
token cost. Global account cap stays **5,000,000** and usable admission budget
**4,000,000 microUSD**. These are per-database application controls, not an
account-wide provider spending limit. No grant has been created for Live.

The proof is conditional on the adapter's existing request shape:

- Exact `claude-haiku-5-5`, direct fixed Messages endpoint, text-only synthetic
  ticket, bounded system/schema, `max_tokens=1024`, effort low.
- One physical POST; SDK retries zero, no redirects, fallback or extra requests.
- No `cache_control` at any level, tools, batch/agent runtime, fast/service-tier
  override, context compaction, or geography override. **Verified global
  workspace default**, not merely omission of a geography field.
- Published rates, model limits and normal usage semantics remain applicable
  to the account when a future approved run begins. Recheck before dispatch.

Independent Review found that omitting `inference_geo` uses the workspace's
`default_inference_geo`, which may be US: see the official
[Workspace contract](https://platform.claude.com/docs/en/api/http/organization/workspaces)
and [data residency controls](https://platform.claude.com/docs/en/manage-claude/data-residency).
Wire omission alone does **not** prove global billing. The Owner workspace is
**NOT VERIFIED** in this phase. A future separately approved preflight must
obtain nonsecret evidence of that workspace's effective global default in
Console before setting `rates_verified`/`bounds_verified` or creating a Live
grant. Unknown or US default: **STOP before credential loading/dispatch**; no
extra workspace/provider API probe is authorized. No console/account setting
is changed here. This condition is manual documentary preflight, not an
automatic workspace-discovery feature in the application.

The same pricing table shows why these exclusions matter: a full-context
5-minute cache write would give $0.627560, a 1-hour write $1.002560, and a 1.1×
geography multiplier on the base bound $0.552816. **$0.55 does not cover those
cases.** No such feature is sent by this adapter. Unexpected cache usage remains
unverified and keeps the reservation; that response check cannot undo external
charges already incurred. Provider billing changes, taxes, account-specific
terms and spend by other applications/databases are outside this local proof.

## Minimal implementation and security behavior

Only production change: `backend/app/services/v2/budget.py` uses
`INPUT_BOUND=1_000_000` and ledger version `claude-2026-12-08-ctx1m`.
Prices, output bound, API/schema, credential resolver, adapter and dependencies
are unchanged. Automatic admission now reserves at least **502,560** microUSD;
an old grant with only 50,000 is rejected before provider use. An explicit future
550,000 reservation must be passed to `create_grant`, not inferred from its cost
limit; CLI/default reservation alone yields the calculated minimum.

BEGIN IMMEDIATE reservations, unique actor/idempotency keys, dispatch checks,
one-send enforcement and persistent request consumption are unchanged. Unknown
usage retains funds; known over-bound usage is recorded in full and disables
further admission even when its cost is below $0.55. Increasing the input bound
does not increase the global account cap or enable Live by itself.

## Verification

New tests cover the exact cost, unchanged global limits, legacy/just-under/exact
admission thresholds, full-context settlement, one-request exhaustion/replay,
and input/output bound breaches. The wire-contract regression also checks exact
top-level fields, plain text blocks and output options, excluding cache/tool/geo
modifiers. Existing concurrency, uncertain usage/restart, missing/conflicting
synthetic credentials and second-physical-send tests remain in the suite.

Before the implementation change, the seven new test cases produced **5 FAIL /
2 PASS**: old-bound admission and full-context acceptance were reproduced.
The first post-change focused run found a test-only wrong error-envelope path
(2 FAIL /65 PASS); it was corrected to the existing top-level `code` contract.
No application error envelope changed.

Full backend suite: **265 PASS56.75s**, retaining258 existing cases and adding7.
Frontend **29 PASS**, Ruff, pip check, TypeScript and production build PASS.
Combined coverage **93.69%** (1632/1704 statements;270/326 branches). Budget
module combined91.97%, missing lines45,56,81,90,112: pending replay, duplicate
reserve, cancel/dispatched and double-settlement rejection branches. These
unchanged gaps are not claimed covered. Browser UI smoke was not rerun for this
backend constant change; earlier39 groups are historical, not current evidence.
No new vulnerability-advisory query or hosted CI was run in this local phase.

One targeted Independent Review round completed: **PASS within conditional
offline scope**, independent67 focused tests PASS12.79s. Its P2 finding that
request omission may inherit a US workspace default was fixed in the preflight
documentation and rechecked; no P0/P1/P2 findings remain open in this scope.
The runtime workspace prerequisite itself remains NOT VERIFIED, not resolved by
the documentation fix. No adapter change was made to bypass it.

| Status | Scope |
|---|---|
| PASS | Conditional documentary context argument, arithmetic, minimal bound change, all265/29 regressions, lint/typecheck/build, pip compatibility, targeted review and delivery-file pattern scan. |
| FAIL | No remaining offline check failure. The earlier red/new-test failures and test-only assertion mistake are disclosed above. |
| NOT VERIFIED | Effective Owner workspace geography, actual provider account/rates/usage/invoice, Claude Live E2E, new hosted CI, fresh vulnerability advisories and rerun browser UI smoke. |

No real environment/key was read, loaded, hashed, copied or changed; Owner DB and
existing processes were not accessed. Owner template content remains excluded
and its metadata unchanged. Index remains empty; HEAD/main/tag are unchanged.

Final evidence and Independent Review are recorded in
[resolution evidence](CLAUDE_BUDGET_BOUND_EVIDENCE.json) after verification.
Live authentication, structured output, actual usage/invoice, API→DB→UI and
persistence of a real Claude response remain **NOT VERIFIED**. A new exact-source
Owner approval is required before any runtime may load a real credential/send.
