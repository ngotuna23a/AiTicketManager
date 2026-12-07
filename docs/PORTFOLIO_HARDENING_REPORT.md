# Portfolio hardening v1.0.0 report

Date: 2026-12-06, Asia/Bangkok. **GO WITH CONDITIONS - local delivery PASS after2 review rounds. STOP at Final Owner Approval Gate.**
Baseline local/remote main verified equal:
`3785a23d89017122ba52dcf525c1989dff0f6f07`. Branch
`fix/v1.0.0-portfolio-hardening` created from a clean tree. HEAD remains baseline;
changes are local/uncommitted. No commit/push/merge/tag/release/Live request.

## Assessment → design → implementation

See PORTFOLIO_HARDENING_PLAN.md. AGENTS, original plan, README, PROGRESS/HANDOFF and
relevant design/source/tests inspected. Three modules, stack and backend 3-tier
preserved. No new endpoint or API payload type/bound changes. Owner approved MIT,
coverage/Ruff dev installs and AUTOINCREMENT for new DBs only. Noreply configuration
is deferred to Git Approval Gate by Owner decision.

| Finding | Reproduction | Resolution / limit |
|---|---|---|
| JS rounds valid signed-64 IDs | Exact API JSON 9007199254740993 vs Number conversion 9007199254740992 | Decimal-string frontend IDs, source-context JSON parsing, exact route validation; older browser fails closed for unsafe IDs |
| SQLite reuses deleted ID | Isolated create A=1, delete A, create B=1 | Owner-approved AUTOINCREMENT for new DBs; existing DBs unchanged, migration gated |

New-DB and legacy-DDL tests verify the distinction. Existing data was not read or
migrated. See ID_MIGRATION_DECISION.md for the proposed offline procedure. Do not
describe existing Owner databases as fixed by a restart.

## Verification evidence

| Check | Status | Actual evidence |
|---|---|---|
| Backend full suite | PASS | 84 passed in 8.15s (fresh-venv source copy); all 69 baseline regression cases retained |
| Backend coverage | PASS | 95.27% combined; statements96.07%, branches89.39%; app only, not scripts/frontend; CI floor 80% |
| Frontend unit tests | PASS | 5 Node tests: precision reproduction, exact IDs, bounds, malformed IDs, older-browser refusal |
| TypeScript / build | PASS | strict tsc and Vite production build, 26 modules |
| Correctness lint | PASS | Ruff E9/F63/F7/F82/F401/F811/F821; no broad style reformatting |
| API/OpenAPI | PASS | Existing full contract validation/drift tests retained, numeric ID bounds unchanged |
| UI smoke | PASS | Chrome: original10 + enhancement11 + exact-ID5 = 26 groups; no JS exceptions, no Live calls |
| Mock evaluation | PASS (execution) | 24/24 valid outputs; Category15/24, Priority12/24, joint9/24; quality limits explicit |
| Safe seed | PASS | New DB has24 synthetic records, no AI provenance; tests refuse existing file and SQLite WAL |
| Dependencies | PASS at check time | pip check, OSV59 pinned Python/dev packages0 advisories, npm audit0 |
| Publishable tree/history patterns | PASS | Known patterns/credential paths only,0 findings; ignored private files never read; exact file/blob counts in portable evidence |
| Independent review | PASS,2/2 rounds | Round1 P1/P2 fixed; round2 independently84 tests/5 Node/TS/build/lint PASS, no new verified findings |
| GitHub-hosted CI | NOT VERIFIED | Workflow local, no approved push or remote run |
| Full Gemini workflow/evaluation | NOT VERIFIED | No new Live calls/quota; historical limited adapter PASS only |
| Existing DB migration | BLOCKED / Owner gate | Explicitly not authorized; legacy reuse remains |
| Remaining implementation FAIL | None identified | Two review rounds complete; existing-data/remote/Live gates explicit |

Coverage is measured by coverage7.18.0 with branch=true, app source only; missed
branches remain, no 100% or full-system claim. No global frontend coverage claimed.
See TEST_REPORT.md and AI_EVALUATION_REPORT.md. Raw reports are under ignored
artifacts/; portable summaries are in [PORTFOLIO_TEST_EVIDENCE.json](PORTFOLIO_TEST_EVIDENCE.json).

Root post-fix run:84 PASS in8.89s. Coverage details:465/484 statements (96.07%),
59/66 branches (89.39%), combined524/550 (95.27%). All43 baseline test functions
and their decorators/bodies are AST-identical, retaining69 parameterized cases;
only one unused import was removed. Collection now has42 unit-directory and42
integration-directory cases.

## UI reproduction (isolated servers only)

Use a NEW EMPTY Mock DB, free ports and matching CORS origin. The executed pair
was API8003/UI5176, database artifacts/portfolio-smoke-20261206-a.db. Existing
8000/5173 servers were left running. Vite's explicit multi-instance option was
used after it reported the existing dev server; no server lock file was deleted.

```powershell
$env:SMOKE_API_URL = 'http://127.0.0.1:8003'
$env:SMOKE_FRONTEND_URL = 'http://127.0.0.1:5176'
$env:SMOKE_SCREENSHOTS_DIR = 'D:\AI-Ticket-Management\artifacts\portfolio-screenshots'
.\.venv\Scripts\python.exe scripts/ui_smoke.py
.\.venv\Scripts\python.exe scripts/enhancement_ui_smoke.py
$env:SMOKE_DATABASE = 'D:\AI-Ticket-Management\artifacts\portfolio-smoke-20261206-a.db'
.\.venv\Scripts\python.exe scripts/portfolio_id_ui_smoke.py
```

Each script owns only synthetic fixtures. The ID script writes only an explicit
artifacts DB and requires both API/DB empty and Mock mode. It verifies list links,
detail, classify, edit and delete on adjacent IDs 9007199254740992/3 without touching
the neighbor. After success, owned fixtures are removed; the isolated DB is empty.
Production hosting, load testing and exhaustive a11y are NOT VERIFIED.

## Independent Review & Fix

Round1 independently ran82 backend tests (8.22s),5 frontend tests,TypeScript/build,
Ruff,Mock evaluation and secret scan. Two verified findings:

| Severity | Finding | Fix / regression |
|---|---|---|
| P1 | Unix seed path containing ? could alias an existing DB through SQLite URL parsing | Reject query separators in resolved path before file creation; test proves os.open never called |
| P2 | Exact-ID smoke with mismatched API/DB could leave synthetic fixtures | Guard UPDATE by unique title/description and rowcount, verify exact API ID, retain original cleanup IDs and verify ownership before deletion; mismatch regression leaves both DBs empty |

No Owner DB was used for reproduction. Root reran fixed ID browser smoke PASS;
new-file-only seed CLI PASS and repeated-run refusal preserved the file SHA-256.
Fresh source-copy install:57 relevant Git-visible files, no .env/DB/node_modules,
new venv install from requirements-dev PASS;84 tests PASS in8.15s,coverage95.27%.
Separate frontend npm ci,5 tests,tsc and build PASS. This is a local source copy,
not a published clone or Linux/Node24 CI execution.

Round2 final: **PASS**, independently84 backend tests in7.40s,5 Node tests,
TypeScript/build26 modules and Ruff PASS; both findings verified fixed, no new
verified finding. Reviewer verified all74 source/design hashes and aggregate
733e0821deef25b2b07c2a126a1e2f84f139457fbf6cab4d91b501d8b0265d9c in
PORTFOLIO_SOURCE_SNAPSHOT.json. Snapshot excludes evolving operational reports;
raw-byte hashes are line-ending sensitive.

## CI and security boundary

ci.yml: backend pytest with branch coverage, correctness lint, current publishable
tree secret scan and offline Mock evaluation; frontend npm ci, unit tests, tsc and
build. Python3.13/Node24 Ubuntu jobs, timeout limits, cancel superseded runs,
contents:read only, Actions pinned to verified full v6 SHAs, checkout credentials
not persisted. No deployment, secret inputs, privileged PR trigger or Gemini call.
Configuration follows [GitHub's secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use).
Actual execution can happen only after Owner-approved Git publication. Badge is
prepared from the real workflow path and labelled remote execution pending.

Security review: strict DTOs, signed-64 bounds, no user-controlled AI metadata,
bound ORM queries, FK enforcement and safe exception handlers retained. Gemini
uses an explicit HTTPS Developer API host/vertexai=False, sends only Ticket
title/description with separate instructions; no tools, no DB access. Structured
output does not prove semantic/injection safety. UI renders text, not HTML.

Secret scan covers Git-visible current files and reachable Git-history blobs;
reports only path/rule/hash, never matching values. Actual ignored .env/credentials
and DBs are excluded and were not read. Known-pattern scans cannot guarantee the
absence of every possible secret. Dependency results are time-specific registry
observations, not security certification. .gitignore excludes credentials, DBs,
coverage/cache/build/node_modules and artifacts.

## Documentation and delivery gates

INVEST acceptance, IA/UI, C4 boundary/tree, ERD, OpenAPI descriptions, class and
sequence diagrams synchronized. Numeric HTTP API unchanged; only new-DB allocation
is Owner-approved. English README includes reproducible seed, clean-clone steps,
architecture/screenshots/demo/tests, truthful AI/CI states, MIT and CV bullets.

**Stopped at Final Owner Approval Gate** after2/2 review/fix rounds. Owner decisions remaining:
approve delivery; separately approve any existing-DB migration, Gemini request
budget, Git actions and confirmed noreply identity. No release created or implied.
