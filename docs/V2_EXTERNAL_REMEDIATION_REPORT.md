# V2 External Review Remediation Report

Date:2026-12-08 (Asia/Bangkok). Baseline reviewed HEAD:
`22cf8fa8a7030201084bfc3959e6a1775ebb2473`.
External result: CONDITIONAL PASS. Decision: **READY FOR REMEDIATION GIT REVIEW**.
Stop at **V2.0 Remediation Git Approval Gate**. Changes are local/uncommitted.

## Scope and before-fix reproduction

Only V2-R3/V2-R4 and requested security/configuration tests were changed. React/
TypeScript/Vite, FastAPI, SQLAlchemy/SQLite, three-tier boundaries, API contract,
schema and budget model unchanged. No v2.1/v2.2 features/dependency additions.
Existing Owner template and prior uncommitted delivery notes preserved/backed up.

R3 fake-fetch reproduction before editing source: login synthetic A, expire its
access token, make a pending request while refresh returns shared-cookie B.
Observed silent identity switch and resource dispatch with B token; after clear,
another automatic refresh could also accept B. R4 reproduction with synthetic
process variables: primary ANTHROPIC_API_KEY alone returned missing; different
primary/legacy values were accepted instead of rejected. Recorded safe booleans
in ignored r3-before.json/r4-before.json; no actual key value/network request.

## R3 fix and races

Refresh now compares against the existing canonical user ID before accepting a
token or allowing a pending request. Mismatch clears private memory, increments
epoch and requires explicit login; further automatic refresh does not bootstrap
a new identity. Old refresh promises are detached on clear/login. Old login/
logout/refresh/resource responses cannot mutate or retry under a newer account.
Logout clears private memory immediately; a network failure does not silently
restore cookies, and a delayed logout cannot clear a later explicit login.

AuthContext broadcasts explicit login in addition to existing logout notifications;
peers clear and require login. SessionStorage contains only a nonsecret per-tab
canonical user ID and sign-in marker, never JWT/refresh token/email/password.
Cold restoration of an existing tab must match its stored ID, including when
notification was missed during reload. The pin can attach to a pending bootstrap
but cannot be erased/rebound; malformed pins fail closed. Active in-memory identity
has priority. Same-ID reload and a genuinely new tab without a prior ID remain
legitimate restoration cases. Explicit login alone changes the pinned identity.

Storage exceptions during automatic restoration fail closed; explicit login can
still operate in memory, and reload may require signing in again. Shared browser
cookies themselves can still be overwritten by late server responses; client
guards detect mismatch instead of claiming to control the browser cookie engine.
Concurrent rotation can still fail closed and require login. Per-tab public ID
is a continuity check, not an authorization token; backend RBAC/session/ownership
continues to enforce access. Manual client tampering/XSS is not an authorization
boundary or a new penetration-test claim.

## R4 explicit credential/configuration contract

Resolver reads credentials only after approved provider/model/runtime/grant/
reservation/dispatch gates. ANTHROPIC_API_KEY is primary; CLAUDE_API_KEY is a
legacy alias. Empty aliases absent, one works, identical dual values work;
distinct nonempty values compare without values in errors and return generic503
PROVIDER_CONFIGURATION_ERROR. Invalid keys fail before SDK construction/send.
Unknown provider refuses before key lookup. Existing Gemini adapter is unchanged;
v2 Gemini paid admission remains disabled pending verified billing/approval.

SDK receives the resolved key explicitly. Poisoned synthetic SDK ambient API key,
auth token/profile and a discovery trap prove no automatic credential discovery.
No Owner .env or credential file was read/loaded/changed; no real-key presence or
value was inspected. Owner does not need to reenter/send a key.

| Setting | Supported / fixed behavior |
|---|---|
|ANTHROPIC_API_KEY |Primary, lazy/gated; generic conflicts |
|CLAUDE_API_KEY |Legacy alias, same rules; no silent precedence for conflicts |
|CLAUDE_MODEL |Supported; exact claude-haiku-5-5 remains mandatory before paid/key use |
|CLAUDE_MAX_TOKENS |Not read as an env control; default1024, internal validation128–1024 |
|CLAUDE_EFFORT |Not an env control; fixed low in adapter |
|CLAUDE_TIMEOUT_SECONDS |Not an env control; default30s SDK/HTTP, internal bound1–60s; not total wall-clock guarantee |
|CLAUDE_MAX_ATTEMPTS |Not an env control; SDK retries0, one physical send, no automatic retry |
|CLAUDE_BUDGET_USD |Not an env control/enforced vendor cap; persisted per-DB account/grants only |

Legacy tuning variables cannot raise output/request/cost bounds or authorize
Live. No automatic fallback to Sonnet/Opus/Gemini. Haiku-only, fixed endpoint,
verified pricing/bounds, persisted request/cost admission and human approval are
unchanged. A configuration failure after dispatch reservation remains held under
the existing conservative service policy; no automatic release/resend/new grant.

## Requested adapter/budget regressions

- Misbehaving fake SDK tries a second physical send: hook blocks it before the
  second transport call. Wrong host/method produce zero transport calls.
- Missing/empty/nonstring/whitespace/control/non-ASCII synthetic keys reject
  before SDK construction; conflict errors contain no submitted values.
- Positive cache-write/read usage produces USAGE_UNVERIFIED, not trusted ordinary
  input/output usage. Service holds reservation, records UNSETTLED and refuses
  duplicate dispatch; it does not invent zero invoice cost.
- HTTP fake integration proves key resolution occurs after paid gates, accepted
  primary/legacy credentials work, missing/conflicting values fail safely and
  no SDK request occurs on failure. Mock startup does not inspect conflicting keys.
- All existing228 backend and14 frontend tests retained; additions are focused
  tests/extra parameter cases, not weakened assertions to make findings disappear.

## Verification results

| Check | Actual final result |
|---|---|
|Full backend |258 PASS56.87s;228 prior +30 new,0 failure/error/skip |
|Frontend |29 PASS;14 prior +15 new |
|Focused backend |60 PASS13.84s; independent reviewer60 PASS9.17s |
|Ruff / pip check / TypeScript / build |PASS; bundle index-BRz-AmJF.js |
|Backend app coverage |1900/2030 combined93.60%;1631/1704 statements95.72%;269/326 branches82.52% |
|Fresh v2 UI |23 groups PASS:16 original +7 cross-tab/new-tab/reload/missed-notification/current-cookie checks;0 JS exceptions |
|Fresh legacy UI |16 groups PASS:10 UI +6 bilingual Mock;0 JS exceptions |
|Review/fix |Round1 FAIL reload-gap variant; fixed with per-tab ID pin; Round2 final PASS; no third round |
|Isolation |New synthetic DB/profile/free ports,0 Live/real key lookup; owned listeners stopped |

One initial v2 smoke run timed out because the harness deliberately disabled
BroadcastChannel and then expected that tab to notify its peer. Corrected only
the synthetic setup, retained application source, reran the entire23-group suite
PASS. This is recorded rather than attributed to an app security fix. Test logs/
profiles/databases remain ignored; no credentials or raw HTTP capture delivered.

Coverage is backend/app only, not frontend/migrations/scripts/provider internals.
There are73 missed statements/57 missing branch arcs;4 existing excluded lines.
Second-send/cache/invalid-key gaps are now exercised. Remaining gaps include
oversized Claude payload/standalone wrapper, some auth error/expiry/race/CSRF
branches, malformed runtime/DB settings and repository CAS fallbacks. The unused
v2 Gemini resolver path remains uncovered; paid Gemini is gated off. No100%
coverage/security claim. Complete per-file missing lines/arcs in
[V2_EXTERNAL_REMEDIATION_EVIDENCE.json](V2_EXTERNAL_REMEDIATION_EVIDENCE.json).

## PASS / FAIL / NOT VERIFIED

PASS: reproduced findings; R3/R4 fixes/regressions, full suites/build/lint/coverage,
39 fresh UI groups/cleanup, final local independent review, unchanged API/schema/
dependencies and protected Owner configuration. Known secret-pattern checks are
limited scans, not proof against every possible encoding. Dependency pins are
unchanged; prior same-day OSV69/npm0 advisory evidence and fresh pip check retained.

FAIL: no unresolved blocking finding in verified offline scope. Round1 review
FAIL and the initial harness failure are preserved above, not hidden. Historical
v1 Gemini HTTP504 remains accepted and was not retried.

NOT VERIFIED: new external acceptance and hosted CI for uncommitted remediation;
actual Claude auth/structured acceptance/accuracy/latency/billing, Owner DB import/
migration, production TLS/deployment/pentest/load/WCAG and independent network
egress capture. Existing published CI at22cf8fa verifies the previous228/14
baseline only. Static app budget/rate card is not a provider invoice cap.

No stage/commit/push/merge/history rewrite/tag/release, Owner DB migration, real
key read, Live request or v2.1/v2.2 implementation. Next action requires Owner Git
approval after reviewing local diff/evidence. Live testing requires a separate
explicit one-request approval under the updated
[Claude plan](CLAUDE_LIVE_VERIFICATION_PLAN.md).
