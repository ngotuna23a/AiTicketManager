# V2 External Review Findings

Reviewed HEAD:22cf8fa8a7030201084bfc3959e6a1775ebb2473.
External review result: CONDITIONAL PASS. Remediation only; no v2.1/v2.2.

| ID | Severity / reproduced before fix | Remediation / current checkpoint |
|---|---|---|
|V2-R3 |Medium. Existing A accepts refresh B from shared browser cookies; pending resource request sends B token. A cleared tab also automatically restores from B cookies. |RESOLVED locally: active/reload canonical-ID pin, explicit-login barrier, fenced delayed responses, cross-tab notifications.29 frontend tests and23 v2 UI groups PASS; independent Round2 PASS. |
|V2-R4 |Medium. ANTHROPIC_API_KEY alone ignored; conflicting legacy/primary keys silently accepted. |RESOLVED locally: lazy explicit aliases/conflict503, all paid gates retained. Full258 backend tests PASS (228 original retained), no SDK discovery/extra send; independent review PASS. |

Reproduction used synthetic accounts/fake fetch and synthetic process variables
before source fixes. Evidence in ignored artifacts/v2-r3-r4-remediation-20261208-owner1/
r3-before.json and r4-before.json. No real env/key or network AI request.
Final verification and local independent review complete; new external reviewer
acceptance/published remediation CI remain NOT VERIFIED until separately approved.

## Independent remediation review (one existing reviewer, two rounds)

Round1 FAIL: one confirmed P2 variant within R3. A reload during a missed
BroadcastChannel notification could start without the earlier identity; a sign-in
marker alone did not pin A. Added per-tab nonsecret canonical user ID, startup
restore pin and fresh-instance/pending-bootstrap regressions. Round2 PASS:
reviewer independently ran29 frontend tests, previously60 focused backend tests,
verified pin/epoch/alias controls and found no further blocker. Full258/coverage
and39 UI groups are parent-run evidence, not attributed to reviewer execution.
No third review round or additional reviewer was used.

## Final evidence and limits

Fresh258 backend PASS56.87s,29 frontend PASS, Ruff/pip check/typecheck/build PASS;
combined coverage93.60%.39 fresh browser groups (23 v2 +16 legacy),0 JS errors,
0 Live calls. Test DBs/profiles/ports new; owned servers stopped. Initial v2
smoke harness expected a login notification from its deliberately disabled
BroadcastChannel; harness-only setup corrected, no app fix hidden, fresh run PASS.
Exact coverage/source/hash/preservation evidence:
[V2_EXTERNAL_REMEDIATION_EVIDENCE.json](V2_EXTERNAL_REMEDIATION_EVIDENCE.json).

Configuration contract: ANTHROPIC_API_KEY primary, CLAUDE_API_KEY legacy; identical
dual values accepted, empty aliases absent, distinct nonempty aliases rejected.
Keys never loaded by settings construction/startup/Mock; resolve only after paid
provider/model/runtime/grant/reservation gates. No SDK credential discovery.
CLAUDE_MODEL is supported but exact Haiku5.5 enforced. CLAUDE_MAX_TOKENS,
CLAUDE_EFFORT, CLAUDE_TIMEOUT_SECONDS, CLAUDE_MAX_ATTEMPTS and CLAUDE_BUDGET_USD
are not env controls in this MVP: output1024 maximum, effort low, timeout30s
default (internal bounds1–60s), one physical send/retries0, persisted budget only.
No env tuning can bypass the approved model/bounds/request/cost gates.

Historical V2-R1/R2 remain resolved in the reviewed baseline; their regressions
are retained. Old evidence228 backend/14 frontend/93.00% is historical; report
new actual counts/coverage separately. Stop: V2.0 Remediation Git Approval Gate.
