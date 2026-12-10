# TEST_REPORT history through 2026-12-10

Historical checkpoints, not current status or authorization. See [current TEST_REPORT.md](../TEST_REPORT.md).
Original pre-cleanup SHA256: `cc0f77cff8b9348749c3b067938af22faf437d33ce03632269477d0113ea1523`.
Content retained in order; relative Markdown links rebased for this directory.

---

# V2.2 hosted Git delivery verification

Source `89e71bd1ef5f5b8b47a43c1b1f5f0952951738a8` passed [offline hosted CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48059444825):366 backend tests66.53s,
44 frontend tests,94.68% combined coverage; Ruff, secret scan, TypeScript and
build PASS. All account authorization/last-admin concurrency/revocation/
reactivation/assignment and existing migration regressions run in that suite.
No source, schema, dependency or provider-policy change in publication. Source
hashes and exact29-file diff verified; private Owner template excluded/unread,
.env untracked/ignored, no sensitive artifact committed. Live requests0.

Final documentation HEAD receives separate offline CI verification in the Owner
handoff. Browser UI, fresh advisory audit, Live and production NOT VERIFIED.
Historical local and earlier release results below remain labeled snapshots.
Gate: **V2.2 EXTERNAL REVIEW GATE**; no merge/tag/release/deploy.

---
## Historical verification checkpoints

# V2.2 final local verification - 2026-12-08

**366 backend +44 frontend =410 tests PASS**, all314 backend case IDs and36
original frontend tests retained.52 new backend +8 frontend cases. Backend
combined coverage **94.68%** (up from94.40%); statements1904/1975=96.41%,
branch arcs339/394=86.04%. Full backend run116.68s. Ruff, TypeScript, build,
pip compatibility, OpenAPI3.0.3/19 runtime operations and known-pattern secret/path
scan PASS (Owner .env.example explicitly excluded/unread). No dependency/schema
changes. Fresh/upgrade synthetic migration, rollback, RBAC/ownership/concurrency,
AI fake-transport regressions all retained in full suite.

Account tests cover ADMIN-only APIs, strict DTO/IDs/filter validation, Argon2id,
duplicates and sensitive output exclusion, stale/version ceiling/no-op, final
ADMIN concurrency, all-session revocation/refresh denial/reactivation, atomic
rollback and assignment/history/restart. Frontend uses actual JSX escaping and
fake account/session transports, not browser automation. Independent rounds1/2
PASS, no open P0/P1/P2. Initial test harness/contract failures and the first
full365PASS/1FAIL YAML indentation run are disclosed in the report; final366
full PASS is after fixes with stable source/contract.

[Review](../V2_2_REVIEW_REPORT.md), [evidence and all measured gaps](../V2_2_TEST_EVIDENCE.json).
Browser UI, hosted v2.2 CI, Live and production NOT VERIFIED. No new browser
attempt, sandbox investigation, provider/key access or Owner DB/config change.
Target **V2.2 FINAL REVIEW GATE**; no Git publication authorized.

---
## Historical verification

# V2.1 hosted Git delivery verification

Source delivery `135d2265402c081908f157567686afec03eda641` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48045331333):314 backend,36 frontend,94.40% combined coverage; Ruff, TypeScript, build and secret scan PASS. All fresh/upgrade synthetic migration, RBAC/ownership/concurrent claim and SQLite rollback regressions are included. Final documentation HEAD is rechecked after publication and supplied in the Owner handoff.

Local314/36 and94.40% remain the previous verification; the hosted run is
additional evidence on the exact source delivery. Fresh/upgrade preservation,
rollback/IDOR/RBAC/race tests execute in full backend suite. Browser smoke not
rerun; Live requests0. No new dependency/source change. Gate: V2.1 EXTERNAL REVIEW GATE.

---
# V2.1 final verification -2026-12-08

**314 backend PASS89.10s /36 frontend PASS**. All265 original backend case IDs
retained (JUnit set comparison), original29 frontend test sources unchanged;
49 new backend and7 frontend tests. Combined coverage**94.40%**, up from93.69%;
statements1807/1878 (96.22%), branch arcs315/370 (85.14%). Ruff/pip check,
TypeScript/production build PASS. OpenAPI3.0.3/16 operations and CORS PUT smoke PASS.
Synthetic fresh0002/true old0001 upgrade preserves data/session/ledger/sequences;
invalid FK and injected post-DDL failure roll back unchanged. No Owner DB migration.

Review Round1 P2 SQLite partial-DDL failure fixed with explicit BEGIN IMMEDIATE
and FK preflight; Round2 independent9 migration tests PASS0.35s, no open findings.
Earlier focused route assertion/harness failures are disclosed in report; final
full suite is post-fix. Browser inventory still fails at Windows sandbox helper
startup: UI smoke NOT VERIFIED, no sandbox investigation. Actual JSX server-
render XSS tests are not a browser smoke. Live and hosted v2.1 CI NOT VERIFIED,
no provider key or dependency change. [Review report](../V2_1_REVIEW_REPORT.md) and
[evidence/gaps](../V2_1_TEST_EVIDENCE.json). Gate: V2.1 FINAL REVIEW GATE.

---
## Historical verification checkpoints

# v2.0.0 release verification - 2026-12-08

Frozen source15f40270bd96c55b096baf589bdbec647fd16ff8: full265 backend tests PASS
66.41s,29 frontend tests PASS, Ruff/pip check/TypeScript/build PASS. Combined
coverage93.69%: statements1632/1704, branches270/326. Current JUnit/coverage are
in ignored artifacts/v2-release-20261208-owner1/; public summary/gaps in
[V2_RELEASE_EVIDENCE.json](../V2_RELEASE_EVIDENCE.json). Hosted feature/main CI
verification follows at exact SHAs before release publication; final run links
are attached to the GitHub Release receipt.

No UI smoke rerun: prior39 groups/screenshots are historical only. Claude Live
NOT VERIFIED,0 requests, permission revoked. No fresh dependency-advisory audit
or clean-clone installation is represented as executed. No source/dependency
changes. Historical failures/fixes remain below. Gate: V2.0 RELEASE COMPLETED -
OWNER REVIEW GATE.

---
## Historical test checkpoints

# Claude E2E UI preflight - 2026-12-08

Exact source15f40270bd96c55b096baf589bdbec647fd16ff8 remains unchanged.
67 focused budget/Claude/config tests PASS12.18s with synthetic fixtures/fake
transports; no real env/key or network request. Hosted265/29/93.69% remains prior
exact-source evidence, not a fresh full-suite/coverage run in this phase.
UI preflight FAIL: native and browser kernels terminate during Windows sandbox
setup. Overall Claude Live NOT VERIFIED; app intents0, physical sends0, clicks0.
No Live DB/grant/runtime/ports, HTTP/elapsed/usage/cost/ledger/restart/edit data.
Nulls in [current evidence](../CLAUDE_E2E_EVIDENCE.json) mean unavailable, not zero
observed usage. No provider failure inferred. Cleanup PASS; no Owner server/DB
interaction. Recommend Offline MVP. Gate: V2.0 FINAL RELEASE APPROVAL GATE.

---
## Historical test checkpoints

# Final budget Git delivery verification checkpoint - 2026-12-08

Frozen application/test hashes match the sealed bound review. Local evidence:
265 backend +29 frontend PASS, combined93.69%, Ruff/typecheck/build/pip check PASS.
Source-delivery commit `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260):265 backend,29 frontend,93.69% combined coverage, Ruff, TypeScript, build and secret scan. This documentation handoff changes no source/tests/dependencies. Final documentation HEAD is rechecked after publication; exact final SHA/run are supplied in the Owner handoff.
No new local suite is represented as executed in this documentation-only delivery step.
Workspace Global PASS is Owner Console evidence, not an API test. Budget Guard
PASS is offline only; actual Claude Live requests0 and Live NOT VERIFIED.
Gate: FINAL BUDGET EXTERNAL REVIEW GATE. Historical results retained below.

---
# Claude budget-bound resolution —2026-12-08

Base HEAD1c3ec1272d69c2f6a107c7a95f4f17c5aa327864 plus the local minimal bound
adjustment: **265 backend tests PASS56.75s**, including all258 existing cases
and7 new cases. **29 frontend tests**, Ruff, pip check, TypeScript and production
build PASS. Combined coverage **93.69%**: statements1632/1704 (95.77%), branches
270/326 (82.82%). No new dependency or Live call. New wire assertions also
preserve no-cache/global pricing assumptions. Browser UI smoke was not rerun
for this backend-constant-only change; prior39 groups remain historical.

The first new-tests-before-fix run was5 FAIL/2 PASS. The first post-fix focused
run had2 test-only error-envelope assertion failures/65 PASS; those assertions
were corrected and the full265 suite then passed. See
[bound report](../CLAUDE_BUDGET_BOUND_RESOLUTION.md) and
[evidence](../CLAUDE_BUDGET_BOUND_EVIDENCE.json), including remaining coverage gaps.
Hosted CI on the uncommitted adjustment and all Claude Live behavior remain
NOT VERIFIED. Stop at Owner Final Budget & Live Approval Gate.

---
# Historical Claude Live E2E preflight —2026-12-08

Exact source1c3ec1272d69c2f6a107c7a95f4f17c5aa327864 unchanged. Overall
**NOT VERIFIED**, stopped before Live because full billed input-token bound
could not be established from inspected official documentation. Physical
Messages requests0, UI classify clicks0; HTTP/elapsed/usage/cost and all Live
API/DB/UI/persistence/edit observations N/A or NOT VERIFIED, not invented zeros.
Offline preflight60 PASS8.82s plus synthetic one-request50,000 microUSD grant
test PASS (second dispatch409, fake calls1). Synthetic settled175 microUSD is
not actual usage. No key/env load, Live grant, E2E server or Owner DB operation.
Managed offline resources closed; no retry/fallback/probe/source/dependency/Git
change. Existing hosted258/29/93.60% evidence remains separate offline proof.
[Report](../CLAUDE_E2E_REPORT.md), [evidence](../CLAUDE_E2E_EVIDENCE.json).
Gate: **V2.0 Final Release Approval Gate**.

---
## Historical remediation verification

# V2 external remediation verification —2026-12-08

R3/R4 baseline22cf8fa; current local uncommitted fixes:258 backend PASS56.87s,
29 frontend PASS, Ruff/pip check/TypeScript/build PASS. All228+14 prior regressions
retained. Combined app coverage93.60%; per-file missing statements/arcs in
[remediation evidence](../V2_EXTERNAL_REMEDIATION_EVIDENCE.json). Fake transports
cover second-send denial/cache usage/invalid keys and lazy primary/legacy aliases.
Fresh39 UI groups PASS (23 v2 including cross-tab/reload/missed broadcast +16
legacy),0 JS exceptions/Live; owned test listeners stopped. Initial harness-only
notification expectation corrected and full v2 rerun PASS, no hidden app fix.
One reviewer/two remediation rounds:Round1 FAIL reload-gap P2, pin fix/regressions,
Round2 PASS. No new hosted run or actual Claude verification. See
[remediation report](../V2_EXTERNAL_REMEDIATION_REPORT.md).
Gate: **V2.0 Remediation Git Approval Gate**.

---
## Historical pre-remediation evidence

# v2.0 final local verification — 2026-12-08

**PASS for approved offline scope; stop at V2.0 Final Implementation Review Gate.**
Branch feature/v2.0-customer-support, unchanged baseline HEAD8d938195124659a2d8973aa86c96fce7abdf4925.
Full final backend run:228 PASS,0 errors/failures/skips,80.143s (119 unchanged
v1 +109 v2). Frontend14 PASS (5 unchanged+9 new), Ruff/pip check/TypeScript/build
PASS. Independent reviewer Round2 also ran228 backend49.39s+14 frontend PASS.

Backend app coverage:1614/1694 statements (95.28%),259/320 branches (80.94%),
combined1873/2014 (93.00%).80 missed statements/61 missing branch arcs are not
hidden or excluded;4 pre-existing excluded lines remain unchanged. Source scope
is app only; migrations/scripts/frontend not measured by this backend coverage.
Per-file exact missing lines/arcs: [V2_TEST_EVIDENCE.json](../V2_TEST_EVIDENCE.json).

| Measured app subset | Statements | Branches | Combined |
|---|---:|---:|---:|
| Unchanged v1 app |528/547 (96.53%) |69/76 (90.79%) |95.83% |
| Added v2 app |1086/1147 (94.68%) |190/244 (77.87%) |91.73% |
| Both |1614/1694 (95.28%) |259/320 (80.94%) |93.00% |

The original v1 coverage is preserved; the broader total includes added code.

Remaining gaps include optional v2 status/priority/category filter branches and
repository CAS guards, malformed token/CSRF defensive branches, chunk/disconnect
body paths, invalid runtime/DB settings, refresh expiry/race/absent-token paths,
budget duplicate/state/invalid-usage guards, Claude request-bound/invalid-key/
cache-usage checks and standalone classify wrapper. Direct default Mock service
branch is exercised by UI smoke rather than instrumented pytest; fake transport
is used by service tests. CLI module __main__ guards and some internal500/503
handlers are also uncovered. Coverage does not prove all security paths or Live.

Chrome:16 v2 groups PASS (3 roles/own vs foreign/Mock human review/mobile360/
KPI/confirmation/session+API+SQLite persistence after restart) and16 legacy groups
PASS (10 UI+6 bilingual Mock).0 JS exceptions/Live requests. Fresh synthetic DBs,
env files not loaded, provider-key lookup forbidden in wrapper, owned listeners
stopped. Safe screenshots in docs/screenshots/v2-*.png.

OpenAPI3.0.3 runtime equality PASS9 paths/12 operations; legacy119 tests/source/
contract and both frozen datasets unchanged. OSV69 packages0 advisories/npm0
vulnerabilities. Secret scan PASS with Owner template explicitly excluded/unread.
Round1 two P2 findings fixed with regressions; Round2 PASS. Reports:
[implementation](../V2_IMPLEMENTATION_REPORT.md), [security](../V2_SECURITY_AUDIT.md),
[independent review](../V2_INDEPENDENT_REVIEW.md).

NOT VERIFIED: hosted v2 CI, real Claude authentication/availability/accuracy/
prices/billing, fresh external install, production TLS/pentest/load/formal WCAG,
Owner DB import. Historical Gemini FAIL504 remains accepted. No unresolved
blocking FAIL in verified offline scope; no Git delivery or Live call performed.

---
## Archived v1 release verification — 2026-12-08

Owner accepts Offline MVP PASS and Gemini Live E2E FAIL HTTP504. Live Gemini
authentication/output/persistence/edit remain NOT VERIFIED; no new Live requests.
Application source/datasets are unchanged from735e3cf.

Current local preflight:119 backend tests PASS (13.67s),5 frontend tests PASS,
Ruff/TypeScript/build PASS; coverage statements528/547 (96.53%), branches69/76
(90.79%), combined597/623 (95.83%). Chrome smoke PASS16 groups (10 core UI +6
bilingual Mock/reload),0 JS exceptions and0 Live calls; new synthetic DB/ports,
envDir:false, all owned listeners stopped. The initial immediate cleanup probe
raced teardown; a fresh complete run with bounded cleanup wait PASS, with no app
change. Evidence remains in ignored artifacts/v1-release-20261208-owner1/.
Hosted feature/main CI and clean-source checks must pass at the actual release
candidate before tagging; final links/results are recorded in the handoff/release.

---

# Gemini Live E2E attempt — latest (2026-12-08)

Owner approved exactly1 synthetic UI-initiated Gemini request at unchanged
HEAD735e3cf59a9c93a77e0f94984d969ed7a4bab204. Overall **FAIL**: provider HTTP hook504
and API classify504. Exactly1 UI click,1 application intent and1 outbound attempt;
AI_MAX_ATTEMPTS=1, no retry/fallback. No successful output was received, so Gemini
authentication, structured-output acceptance, classification API→DB→UI, reload/
backend-restart persistence and human edit remain **NOT VERIFIED**.

PASS: new isolated DB/unused ports, synthetic creation from UI, one-request budget,
observed secret containment and cleanup. All owned test API8007/UI5180/Chrome9233
listeners stopped; Owner DB/servers and actual .env unchanged. Key/config values
not printed; no raw provider body/headers captured. No additional testing after
failure except safe cleanup/evidence/documentation. Offline MVP remains PASS.

See [GEMINI_E2E_REPORT.md](../GEMINI_E2E_REPORT.md) and
[sanitized evidence](../GEMINI_E2E_EVIDENCE.json). No full test rerun is claimed for
this documentation-only follow-up. No commit/push or further Live call. Stop at
**Final Release Approval Gate**; current one-request budget is exhausted.

---
## Archived offline AI remediation verification

# Final AI quality verification — latest (2026-12-07)

Current local result:119 backend PASS15.98s; independent119 PASS7.50s.5 frontend
tests,strict TypeScript,Vite build26 modules,Ruff correctness lint,pip check PASS.
32 Chrome groups PASS on isolated Mock8005/5178 with0 JS exceptions. App coverage:
528/547 statements96.53%,69/76 branches90.79%,combined597/623=95.83%;19 statements
and7 arcs remain missed. Scripts/frontend excluded from this coverage metric.

All84 prior cases retained. Only RV-08's existing test function changed: replace
the requirement to make mistakes with metric correctness/consistency assertions.
Other54 old test functions/decorators remain AST-identical. Known perfect/mixed/
invalid fixture predictors verify counts; fake-Gemini tests verify distinct default
reports and preserved approval/request-budget gates without any Live call.

Baseline24 Before15/12/9 → final24/24/24 (Category/Priority/Joint counts). Holdout24
Before9/8/4 → first-after15/14/10 → final diagnostic16/14/10. Datasets unchanged;
first-after retained, no held-out label tuning.2 review/fix rounds done, all4
verified findings fixed. Raw artifacts ignored; portable evidence and full failure
list: FINAL_AI_QUALITY_EVIDENCE.json / FINAL_AI_QUALITY_REPORT.md.

Latest hosted CI remains the previously published13b91d1 PASS. These new local
changes are NOT VERIFIED on hosted CI until separately approved push. No Owner DB
read/migration, API/schema/dependency change or Live API. Stop at Git Approval Gate.

---
## Archived portfolio hardening verification

# Portfolio hardening verification - latest (2026-12-06)

Current implementation:84 backend tests PASS in8.89s (root),8.15s (clean-source copy) (69 baseline retained),5 frontend Node tests PASS,strict TypeScript/build26 modules PASS,correctness Ruff PASS; app statement+branch coverage95.27% (484 statements,19 missed;66 branches,7 partial). Original10+enhancement11+exact-ID5=26 Chrome workflow groups PASS with0 JS exceptions on isolated Mock8003/5176. OSV59 packages0 findings,npm audit0,pip check PASS.24-case Mock label matches:Category15,Priority12,joint9. No Live calls.

Independent review2/2 PASS; root84 PASS8.89s, independent84 PASS7.40s; PORTFOLIO_HARDENING_REPORT.md and AI_EVALUATION_REPORT.md supersede historical results below. Coverage excludes scripts/frontend; remote CI and Gemini evaluation/E2E remain NOT VERIFIED. Existing-DB migration explicitly gated.

Final evidence: PORTFOLIO_TEST_EVIDENCE.json;74-file source/design snapshot independently verified, aggregate733e0821deef25b2b07c2a126a1e2f84f139457fbf6cab4d91b501d8b0265d9c. Coverage: statements96.07%,branches89.39%,combined95.27%. No selected-scope unresolved FAIL. Existing-DB migration BLOCKED by explicit Owner gate; CI/Gemini NOT VERIFIED.

---
## Historical verification reports

# Test report

Date: 2026-12-06. Environment: Windows, Python 3.13.9 (.venv), Node 26.14.0, npm 11.21.3. All automated tests use mock/fake AI; **no live Gemini request in automated tests**. Later Owner-authorized manual live checks are recorded separately below.

Latest run: Module Enhancement completed implementation/testing; see MODULE_ENHANCEMENT_REPORT.md. Earlier Phase5/6/hardening results below are historical evidence. No Live API in the enhancement task.

Final status: selected enhancement scope PASS after2 independent rounds;69 tests and21 browser workflow groups PASS. Current evidence below supersedes historical sections.

Current enhancement evidence:32 unit/37 integration; implementer69 PASS in7.36s, independent final69 PASS in6.73s. Browser original10 + enhanced11 groups PASS (mock/isolated DB), TypeScript/build PASS. All44 original regression cases retained. Review findings and fixes are in MODULE_ENHANCEMENT_REPORT.md, final56-file source/design digest in MODULE_REVIEW_FIX_SNAPSHOT.json. No Live API or schema/dependency changes in this task. Primary8000/5173 restarted on the same existing demo DB;24-record full-response fingerprint unchanged, resolution25% and10-row page verified read-only.

## Executed checks

| Type | Command / evidence | Result |
|---|---|---|
| Unit | backend cwd: `..\.venv\Scripts\python.exe -m pytest -q` includes tests/unit | 32 PASS |
| Integration/API | same full suite, tests/integration | 37 PASS |
| Full suite | backend cwd: `..\.venv\Scripts\python.exe -m pytest -q` | **69 passed in7.36s**, independent69 PASS in6.73s;0 failed/skipped (all44 baseline retained) |
| OpenAPI | three contract tests in full suite: openapi-spec-validator 0.9.0 + OAS30Validator | 3.0.3 valid, routes/operationIds/parameters/DTO fields/enums/lengths/statuses/actual response shapes match |
| Frontend | frontend cwd: `npm run build` | TypeScript + Vite production build PASS,25 modules |
| Lint | no lint configuration introduced | NOT CONFIGURED; TypeScript strict check used |
| Real UI smoke | root cwd: scripts/ui_smoke.py + enhancement_ui_smoke.py | **10 original +11 enhancement groups PASS**, zero JS exceptions |
| Swagger browser | same UI smoke, `/docs` | all 7 operations rendered from canonical `/openapi.json`; screenshot inspected |
| Gemini adapter | unit fake client/actual SDK MockTransport tests | PASS; no tools, default1/optional2 transient-only attempts, finite timeout |
| Gemini live | later Owner-requested key check, one successful synthetic direct adapter call | Limited adapter PASS; API persistence/UI NOT VERIFIED |
| Python advisories | root: `.\.venv\Scripts\python.exe scripts/audit_dependencies.py` | 57 pinned packages checked, 0 findings after pytest9.0.3 fix |
| npm advisories | frontend: `npm audit --json --package-lock-only` | 0 vulnerabilities |

## Coverage of behavior (not a measured coverage percentage)

- CRUD defaults, trim, required/unknown/null fields, lengths, enums, missing/invalid IDs, stable list ordering and individual/combined filters.
- PATCH omission/null, data preservation, metadata invalidation, delete 204 no body, empty/nonempty stats.
- Strict AI result validation, deterministic mock, safe timeout/upstream/config errors, unchanged record on errors, classification source/time persistence.
- Atomic stale-update 409 and deletion 404; no transaction held across AI; SQLite FK, seed idempotence and rollback.
- CORS restriction, sanitized internal errors, canonical contract validation/drift and actual JSON payload validation.

## Browser evidence

The browser tools and node_repl helper failed initialization (`sandbox setup refresh had errors`) even after reset. Used installed Chrome headless with an isolated profile, local CDP WebSocket and the existing websockets dependency instead; no extra browser package installed.

Backend was explicitly `AI_MODE=mock`, `DATABASE_URL=sqlite:///./demo-smoke.db`, no access log, bound to 127.0.0.1:8000. Frontend at 127.0.0.1:5173. This is separate from normal tickets.db and every pytest temporary DB.

Verified: empty dashboard/list → create → deep-linked detail → combined filters → classify Mock/Demo → offline network error retains displayed record → retry → edit clears old AI metadata → actual dashboard counts → mobile 390px viewport → delete cancel/confirm → missing Ticket → rendered Swagger. Desktop 1280x900 and mobile screenshots inspected visually. `artifacts/ui-smoke.json` contains machine-readable results (ignored artifact); public synthetic screenshots retained in `docs/screenshots/`.

Screenshots: [dashboard](../screenshots/dashboard.png), [mobile](../screenshots/dashboard-mobile.png), [classification](../screenshots/ticket-classified.png), [AI error](../screenshots/classification-error.png), [empty](../screenshots/dashboard-empty.png), [Swagger](../screenshots/swagger.png).

The smoke driver initially timed out waiting for native confirmation, after completing create/classify/edit/dashboard. Fixed CDP dialog event handling and reran the entire flow successfully. Only its own known synthetic record was cleaned up; no Owner database touched.

## Findings corrected during Phase 5

1. Dependency resolver rejected Pydantic 2.12.4 with google-genai 3.7.0: pin 2.12.5; isolated install succeeded.
2. Canonical spec path pointed one parent too high: fixed before UI verification; regression contract tests PASS.
3. TypeScript 7 required side-effect CSS types: added Vite client declaration; build PASS.
4. SQLAlchemy SQL parameter logging is hidden to avoid accidental Ticket payload disclosure in DB diagnostics.

## Phase 6 review/fix verification

- Pre-fix rerun after hide_parameters: 39 passed in 2.94s; `python -m pip check`: No broken requirements found.
- Independent reviewer: snapshot matched, 39 passed in 2.37s. Found one Medium identifier overflow; no Critical/High. See REVIEW.md.
- Fixed signed64 ID upper bound in Path/response DTO/OpenAPI. New regression checks GET/PATCH/DELETE/classify above max =>422, valid max missing =>404.
- Added actual google-genai client + httpx2.MockTransport test: request serialization and structured response parsing, exactly one intercepted request, no network.
- Final full suite: **41 passed in 2.25s**. Frontend source unchanged since successful TypeScript/build; no unnecessary rebuild.
- Restarted backend on final source (PID 26876) with the same isolated mock DB. Entire Chrome smoke rerun: **10 checks PASS**, zero JS exceptions, Swagger seven operations rendered. Screenshot artifacts refreshed from that run.
- .gitignore verified: real env files, venv, node_modules, dist, demo DB and artifacts ignored; safe .env.example templates retained. No secret literal or raw provider logging found in targeted source review.

Limits: no live provider, load/performance tests, independent penetration test, exhaustive accessibility/assistive-technology testing, or production readiness claim. Final hardening adds a limited source/known-advisory security audit below. Swagger CDN assets need network; mock app itself does not after installation.

## Final Delivery Hardening rerun

- pytest upgraded8.4.2 →9.0.3 in project venv to fix known tmpdir advisory; direct/lock/installed versions aligned. No system packages changed.
- New regression: tiny positive AI timeout remains >=1ms. Actual SDK MockTransport regression now also sets ambient backend/base-URL overrides and asserts the intended Gemini Developer API host.
- NUL user text previously caused500, now422 before persistence; NUL AI summary now502, prior record preserved. Canonical OpenAPI regex rejects NUL too; validators checked with real instances.
- Entire suite: **44 PASS in2.22s**; pip check PASS. TypeScript/Vite build rerun PASS,23 modules. No lint configured.
- Full real Chrome smoke rerun: **10 checks PASS**,0 JS exceptions, Swagger seven operations visible; mobile/Swagger screenshots visually rechecked. Backend8001 uses only artifacts/final-hardening-smoke.db and mock; frontend5174 configured for8001. Original8000/5173 app and DB untouched.
- Commands: root `SMOKE_FRONTEND_URL=http://127.0.0.1:5174`, `SMOKE_API_URL=http://127.0.0.1:8001` process variables, then `.\.venv\Scripts\python.exe scripts/ui_smoke.py`. Default smoke URLs remain5173/8000.
- OSV audit of57 resolved Python dependencies initially returned two aliases for one pytest advisory; after fix0 findings. npm audit0. Redacted pattern-based source/docs/template scan0 secret matches; actual credential files deliberately not opened.
- Current hardening changes are self-reviewed; independent review applies to the earlier41-test snapshot only. No new independent review, live Gemini or production verification claimed.

## Owner follow-up — convenient .env

Owner requested local .env convenience. Created safe backend/.env only if absent (blank key/model, mock default), without reading it back; existing credentials would be preserved. Updated startup docs to Uvicorn --env-file .env and declared already-installed/locked python-dotenv1.2.4 directly. Temporary non-secret env-file loading, process-variable precedence and app import PASS; pip check PASS; actual backend/.env ignore verified. No real credential file read, no Live API, no full-suite rerun for this CLI/docs-only change. Earlier44-test/build/browser evidence remains historical.

## Owner-requested live Gemini key check (latest)

Owner explicitly asked to verify their configured key. Config was loaded privately, with only presence booleans and safe diagnostics returned; no key/model values/file contents retained. Persistent mode is not Gemini; no credential file modified.

Three synthetic live attempts exposed HTTP400 schema incompatibility: response_schema contained unsupported additional_properties from the strict Pydantic DTO. Changed only the provider schema to an explicit supported subset; local strict output validation is unchanged. Actual SDK wire regression checks fields/enums and absence of unsupported additional-properties keys. All44 offline tests PASS in2.19s.

One post-fix isolated API/TestClient check returned503 (no conclusion about its provider cause). Final direct adapter live request PASS: category BILLING, priority LOW, valid synthetic invoice summary. This verifies this key/model can authenticate and produce validated structured output for one case. No Owner Ticket or PII sent, no Owner database touched. Live persistence/UI/failure recovery/quota reliability/quality evaluation remain NOT VERIFIED. No more automatic live calls; Owner should set AI_MODE=gemini locally and restart before manual UI review.
