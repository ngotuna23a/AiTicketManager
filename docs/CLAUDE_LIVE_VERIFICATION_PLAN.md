# Owner-approved budget / Git delivery checkpoint - 2026-12-08

Stop at **FINAL BUDGET EXTERNAL REVIEW GATE**. This approval publishes frozen
budget-bound changes only; it does not authorize any Live request or grant.
Workspace Global is now **PASS from Owner Console evidence**: workspace storage
geo United States; inference Global by default, any geo allowed. No Admin API
was called, no key inspected, no settings changed, no raw image/Workspace ID
committed. The image review is reported by Owner, not re-observed in this task.

Accepted limits: exact claude-haiku-5-5, input1,000,000, output1024, effort low,
SDK timeout30s/retries0, no redirect/fallback, single-request reservation/cap
550,000 microUSD; estimated token bound502,560, global cap5m/usable4m unchanged.
This reservation is not a provider invoice cap. No Live grant has been created.

After external review and a separate exact-source Live approval only: recheck
Console/account conditions and official model/rates/billing units, confirm global
inference and no cache/tool/geo surcharge; unknown or US stops. Then use NEW
synthetic DB/free ports and run offline one-send/budget preflight before lazy key
resolution. Do not read private configuration outside the approved backend
runtime. Create an explicit reservation550000/cost_limit550000/request_limit1
persisted grant only when separately authorized. No model-list/token-count/
Admin API/warmup probe; no retry/additional grant/fallback if uncertain.
Actual authentication/structured output/usage/E2E remain NOT VERIFIED; sends0.

See [current report](CLAUDE_BUDGET_BOUND_RESOLUTION.md) and
[evidence](CLAUDE_BUDGET_BOUND_EVIDENCE.json). Earlier NOT VERIFIED workspace
statements below are historical, superseded by the dated Owner evidence above.

---
## Historical Live preparation checkpoints

# Claude Live Verification Plan — NOT AUTHORIZED / NOT EXECUTED

## Current bound checkpoint — 2026-12-08

The [budget bound resolution](CLAUDE_BUDGET_BOUND_RESOLUTION.md) supersedes the
older 32,768 input assumption and $0.05 proposal below. Previous preflight sent
zero requests. Current work is offline only; stop at **Owner Final Budget & Live
Approval Gate**. The local bound change is not part of reviewed HEAD
`1c3ec1272d69c2f6a107c7a95f4f17c5aa327864`; bind any later approval to exact
source hashes/review evidence. No Live grant/runtime is created now.

For a future separately approved synthetic E2E: recheck the linked official
sources and exact adapter request contract; require one request, cost limit
**550,000**, explicit `reservation_micro_usd=550000`, output1024, effort low,
HTTP/SDK timeout30s, retries0. Input policy is the full **1,000,000** context;
upper-tier token cost is **502,560 microUSD**. Global cap5,000,000 / usable4,000,000
stay unchanged. Do not use a legacy50,000 grant; admission must deny it.

No prompt caching, tools, compaction, batch/agent runtime, fast/service-tier or
US-geography override is allowed by this proof. Wire omission does not establish
global: provider uses workspace `default_inference_geo`. Before verifying the
grant's rates/bounds, require nonsecret Console evidence that the effective
workspace default is **global**. Currently **NOT VERIFIED**. If US or unknown,
STOP before credential loading/grant/dispatch; do not call a workspace API probe
or change account configuration. Check the actual wire shape with fake
transport before execution. Cache writes/US multiplier invalidate $0.55
sufficiency. An estimate, env budget variable or local ledger is not an invoice
cap. Any changed rate/feature/uncertain assumption stops preflight before key
resolution. Do not add a count-token/model-list/warmup probe.

Only after separate Owner Live approval: isolated NEW synthetic DB and free
ports, existing lazy alias resolver, no private config overwrite, one UI Classify
click, then existing API/SQLite/UI/reload/restart/manual-edit checks below. No
retry/new grant/fallback after any failure. Preserve unknown reservations and
stop only owned processes. Real key/account availability remains uninspected.

---
## Historical preparation snapshots — superseded where noted above

## R3/R4 remediation configuration checkpoint —2026-12-08

No new Live permission. Exact reviewed remediation SHA must be approved after
the current Git gate; published22cf8fa is the external-review baseline, not proof
of these uncommitted fixes. All key compatibility tests use synthetic variables.
Owner's real .env/key presence/value remains uninspected and unchanged.

Future approved launch runtime should privately pass ANTHROPIC_API_KEY and/or
legacy CLAUDE_API_KEY to the explicit resolver, never directly rely on SDK
automatic discovery. One nonempty name works; equal dual values work; conflicting
nonempty values fail with generic503 before SDK construction. Empty aliases
are absent; malformed/whitespace keys are rejected, not silently trimmed. Key
resolution remains after runtime/provider/model/grant/reservation/dispatch gates.
No key reentry, shell printing, copying env files, debug logging or key in UI/CI.

| Existing process setting | Supported behavior / fixed security contract |
|---|---|
|ANTHROPIC_API_KEY |Primary, lazy only after approved gates |
|CLAUDE_API_KEY |Legacy alias, same lazy/conflict rules |
|CLAUDE_MODEL |Supported; Live still requires exact claude-haiku-5-5 |
|CLAUDE_MAX_TOKENS |Not an env control; max_output_tokens defaults1024 and internal bounds128–1024 remain |
|CLAUDE_EFFORT |Not an env control; adapter fixes low |
|CLAUDE_TIMEOUT_SECONDS |Not an env control; SDK/HTTP default30s, internal validated1–60s, not a hard total deadline |
|CLAUDE_MAX_ATTEMPTS |Not an env control; one physical send, SDK retries0, no fallback |
|CLAUDE_BUDGET_USD |Not an env control/cap; persisted per-DB account/grants enforce admission |

The legacy tuning/budget variables do not override these constraints. Preflight
must inspect the effective safe nonsecret settings and persisted one-request
grant/balance, not assume old env names changed behavior. If different settings
are required, stop for reviewed configuration/design approval. Missing/conflict
failure after reservation is held as uncertain by existing fail-closed service;
do not retry or release the reservation automatically.

Second-send/different-host/method denial, cache usage and malformed key handling
now have fake-transport regressions; cache/unverified usage retains reservation
and prevents duplicate dispatch. Actual authentication/usage billing is still
NOT VERIFIED. Never interpret synthetic coverage as permission for an extra
preflight API request or model/token-count probe.

---
## Archived prior preparation snapshot — key alias/tuning statements superseded above

Preparation checkpoint2026-12-08: proposed budget is exactly **one** provider
request, not permission to execute. Reviewed source is the local frozen v2 tree;
the remapped v1 baseline is26d650634441e91869551ad0a3845cab8bf63f91 (historical
8d938195124659a2d8973aa86c96fce7abdf4925 has identical tree). After future Git
publication, bind execution to the exact externally reviewed v2 feature SHA,
not just this v1 baseline. [Review packet](V2_FINAL_REVIEW_PACKET.md) records
source hashes, test evidence and security-critical gaps.

## Preparation completed without execution

Official model/structured-output/pricing documentation was rechecked on2026-12-08:
[model ID](https://platform.claude.com/docs/en/models/haiku-5-5/overview),
[output configuration](https://platform.claude.com/docs/en/build-with-claude/structured-outputs),
[pricing](https://platform.claude.com/docs/en/about-claude/pricing). The model ID
is claude-haiku-5-5. The static ledger uses conservative0.50/2.50 USD per MTok;
the pricing page distinguishes short/long-prompt tiers. This documentary check
does not verify account entitlement, actual schema acceptance, invoice cost or
the app's token-bound assumption. Recheck all of those before granting Live.

Owner reported an existing key/config in backend/.env. Presence/value was not
inspected here. Future separately approved backend launch runtime may privately
resolve only the needed CLAUDE_API_KEY and allowed model setting from that existing
configuration. V2Settings itself intentionally does not load dotenv. Do not pass
the key through CLI text, print shell env, dump all settings, copy env files or
ask Owner to reenter/send it. An isolated launch wrapper must keep any secret
loading in the backend process boundary; no browser/frontend/log/report access.
Other CLAUDE_* variables cannot override fixed model/request/cost gates silently.

Before dispatch, verify in the synthetic DB: request_limit=1, consumed=0, grant
unexpired/nonrevoked, provider=CLAUDE, model exact, rates_verified/bounds_verified,
reservation>=50,000 microUSD, cost_limit=50,000 microUSD ($0.05) unless separately
approved otherwise, account enabled and spent+reserved+reservation<=usable.
Then assert the runtime approval and that same grant ID. No paid preflight:
no /models, /count_tokens, warmup, evaluation dataset or second request. The
application's retry0/fixed-endpoint hook and budget tests are offline evidence;
the still-uncovered second-send/cache/invalid-key branches are not claimed PASS.
Any additional preflight must use fake transport only and stop if a gate fails.

Safe future evidence fields: reviewed SHA, source/mode, grant request count,
one application intent/physical-send count, safe HTTP status/error class,
input_tokens/output_tokens, reserved/actual estimated microUSD, ledger state,
synthetic ticket category/priority/summary/source/time/status/version and cleanup.
No authorization/cookie/token/key/header/raw provider body capture. When trusted
usage I/O is present, ledger estimate is ceil((I+5*O)/2) microUSD, converted to USD
by dividing by1,000,000. Report measured token counts and this conservative
estimate separately from actual invoice charge (NOT VERIFIED). Never populate
unknown usage/cost as zero or release a dispatched reservation on assumption.
The30s configured SDK/HTTP timeout is not evidence of a hard total wall-clock
deadline. Record observed elapsed time safely; timeout still ends this one-shot
verification without a retry, probe, new key/grant or provider fallback.

All preflight checks that would create a DB/grant, load a key or start a Live
runtime remain pending separate Owner approval. **No Live request executed.**

---
## Detailed proposed procedure

Current implementation uses Mock by default; all Claude evidence is synthetic
MockTransport. Authentication, account/model access, billing bounds, Live output,
latency, quality and full Live E2E are **NOT VERIFIED**. Gemini's earlier504 result
remains unchanged and gives no Claude quota permission.

## Required new Owner approval

Propose exactly **1 synthetic Claude request**, exact `claude-haiku-5-5`, no retry,
no fallback, output<=1024, finite30-second timeout, one new test DB/free ports,
cleanup, and safe metadata only. Owner must explicitly approve that request and
reconfirm current pricing/billable overhead/bounds before execution. Never use
Sonnet/Opus. If pricing/bounds cannot be verified, keep Live disabled.

The existing private backend/.env contains Owner configuration; **do not request
the key again, cat/print/hash/copy/rewrite the file or pass key values in CLI**.
Only after separate Live approval may backend runtime privately load it and use
the guarded key resolver. Report missing/configured booleans or setting names,
never values. SDK2.18 takes explicit API key and fixed HTTPS base; no credential
discovery, debug HTTP logs or raw provider errors. Frontend uses envDir:false and
only public VITE API origin/version; no inherited private provider/JWT settings.

## Preparation after approval only

1. Reverify exact reviewed source/branch and uncommitted whitelist, no application
   or schema drift. Preserve Owner config/DB/servers. Pick new synthetic paths
   and free API/UI/browser ports; no server termination except owned test processes.
2. Bootstrap NEW test DB with prompted/generated temporary synthetic identities;
   create one synthetic customer request via UI. Keep passwords/tokens private
   in memory, not reports or command arguments. No real customer data.
3. Revalidate official [model](https://platform.claude.com/docs/en/models/haiku-5-5/overview),
   [structured output](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
   and [pricing](https://platform.claude.com/docs/en/about-claude/pricing). Current
   app's static conservative card uses0.50/2.50 USD per million input/output;
   any incompatible pricing needs review, not an env override. Inspect all
   billable units and verify the bounded-input/output assumption. `.env` budget
   variables do not enforce spend; a vendor invoice cap is not guaranteed.
4. Create a local Owner grant on that test DB only: requests1, cost cap50,000
   microUSD ($0.05) or a separately approved larger conservative reservation,
   expiry<=24h, explicit approval reference and verified rates/bounds. The global
   app account cap stays<=5,000,000 microUSD with4,000,000 usable. Do not treat
   this proposal as an already-created grant. No such Live grant was executed
   against an Owner database during implementation.
5. Select AI_MODE=claude, V2_LIVE_APPROVED=true and that grant ID only in the
   isolated runtime after approval. Use the unchanged existing private key;
   never send it to browser or enable HTTP tracing. Attempt count1 and SDK
   retries0 are enforced in code; redirects/other endpoints blocked. Offline
   fake preflight must first prove second-send denial without any real request.

## Single request and acceptance

STAFF signs in, opens that ticket and selects Classify **once**. No automatic
retry if timeout/error. Record only app intent/physical-send counters, status,
safe token usage/cost and synthetic ticket fields. A successful case must show:

- Provider authentication accepted and valid structured category/priority/summary.
- Source CLAUDE and UTC classified_at; status unchanged; version incremented.
- API → SQLite → UI agree. Reload UI and restart only the test backend with the
  same DB/JWT configuration; saved classification/session behavior persists.
- Human category/priority edit works without another classification request;
  source/summary provenance remains. Text edit by ADMIN clears stale summary.
- Grant requests consumed<=1, no fallback, reserved/actual ledger agrees with
  trusted usage; no secret in captures or artifacts. All owned servers stop.

If failure: record safe status/class only and stop; authentication cannot be
inferred from timeout. Dispatched or unknown billing stays reserved; no automatic
refund/reconciliation/new grant or request. New approval is needed for any retry.
Even a successful single case proves only limited E2E, not general Claude accuracy.
No24-case evaluation or holdout run is authorized by a one-request approval.

Deliver a separate Claude E2E report and sanitized evidence, then return to Owner
review. No commit/push/migration/publication is implied. **Currently0 Live calls.**
