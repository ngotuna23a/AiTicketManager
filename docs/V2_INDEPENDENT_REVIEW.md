# v2.0 Independent Review & Fix

Owner explicitly authorized one read-only sub-agent reviewer, at most two rounds.
Reviewer did not author implementation, edit files, inspect credential files/
Owner DB or call Live APIs. No additional reviewer/implementation agents.

## Round1 — FAIL, two confirmed P2 findings

| ID | Confirmed trigger / impact | Fix / regression |
|---|---|---|
| V2-R1 | AuthSession request pending under account A; logout/login B; old401 clears B or GET retries under B. Late200 could also return stale data | Request epoch checked before dispatch/refresh/retry/clear/return;3 frontend regressions POST401/GET401/GET200 |
| V2-R2 |120 unique emails from one IP/window:100 responses429 but121 throttle buckets persisted | Consume IP bucket first and stop before account allocation; regression expects120 attempts ->20 normal failures/100 rejected, bounded21 rows |

Reviewer independently ran101 v2 backend and11 frontend tests PASS before fixes;
those results did not cover the two gaps. Cross-tab refresh-rotation race is an
accepted fail-closed residual in the approved UI contract, not a silently closed
finding. No confirmed BOLA/RBAC or budget/Claude request-bound bypass found in
round1. Parent also fixed pytest test-module namespace collision without editing
the119 frozen v1 tests; full221-case run then PASS.

## Round2 — PASS

The same read-only reviewer verified both fixes and their regressions, then
independently ran228 backend tests (49.39s) and14 frontend tests: all PASS.
No new blocking finding. The JSON media-type/body guard, bootstrap/grant CLI
tests and runtime/canonical12-operation contract are within approved scope.
The parent final coverage run separately passed228 tests (80.143s).

Residuals: concurrent cross-tab refresh can fail closed and require login;
expired session/refresh-hash retention needs later maintenance. Actual Claude
authentication/quality/pricing and a vendor invoice cap remain NOT VERIFIED.
Two rounds are complete; no additional reviewer round was used. This is a local
implementation review, not an external release approval or penetration test.
