# Owner-approved Git delivery addendum — 2026-12-07

Owner approved exactly43 whitelist files in the3 groups below, feature-branch push
and offline CI, with **RV-05 remaining PARTIALLY RESOLVED**. Confirmed GitHub noreply
is used for author/committer per command; no global Git config change.

- Group1 committed: `2b61ce154a3fc047a4d46440845447e31bbe6b2b`.
- Group2 committed: `1fbe6e6ec1bf2cba23404428c3cb56b9dd3ebb98`.
- This addendum is frozen before the third documentation commit and push. Exact
  final HEAD, remote equality and hosted CI result are verified after push and
  supplied in the delivery response/Actions run; they are not invented here.
- README publication/Quickstart wording is updated for the approved review branch.
  This is documentation only. The original74-file review snapshot stays preserved;
  its delivery_documentation_update records the README hash override. All other73
  entries remain byte-identical; no application/test/tool/workflow change is made.
- Target delivery boundary: **External Independent Review Gate**. No PR, main
  merge, force push/history rewrite, DB migration, tag/release or Live call.

The original packet below is the dated **pre-approval** inventory/evidence and
proposal. Its unstaged/unpublished/Git Approval Gate statements describe that
preparation checkpoint, not a claim about the eventual pushed tip. The whitelist
and6-resolved/1-partial finding dispositions are unchanged.

---

# Final Release Review Packet — v1.0.0 candidate

Prepared: **2026-12-07, Asia/Bangkok**. **Feature Freeze; STOP at Git Approval Gate.**
This is a review/publication proposal, not a release or permission to run commands.
Implementation is unchanged in this preparation task. Only this packet,
EXTERNAL_REVIEW_FINDINGS.md, PROGRESS.md and HANDOFF.md are added/updated here.

## 1. Git state and reviewed source

| Item | Verified state |
|---|---|
| Local branch | fix/v1.0.0-portfolio-hardening |
| HEAD / required baseline | 3785a23d89017122ba52dcf525c1989dff0f6f07 |
| Remote origin | https://github.com/ngotuna23a/AiTicketManager.git |
| Remote main (read-only ls-remote) | Same baseline SHA |
| Remote feature branch | Not present at check time; no push performed |
| Index | Empty; no staged changes |
| Working tree | 43 proposed files:22 modified tracked,21 new untracked; no deleted/renamed files |
| Frozen review snapshot | 74/74 raw-byte hashes match PORTFOLIO_SOURCE_SNAPSHOT.json |
| Snapshot aggregate SHA-256 | 733e0821deef25b2b07c2a126a1e2f84f139457fbf6cab4d91b501d8b0265d9c |

The existing hardening work arrived as41 unstaged/untracked files. This task adds
two review documents, giving43 candidates. Original design/source remain frozen;
operational reports are excluded from the74-file snapshot. Git may normalize
CRLF/LF on commit. This Windows raw-byte snapshot is historical review provenance,
not a portable Linux clone gate; use published Git SHAs/diffs for GitHub review.

## 2. Delta from baseline3785a23

- Frontend keeps IDs as exact decimal strings, preserves raw numeric JSON tokens,
  validates signed-64 routes and safely refuses unsafe IDs on older browsers.
  Backend numeric wire contract/bounds and seven endpoints are unchanged.
- New Ticket tables use Owner-approved SQLite AUTOINCREMENT; legacy tables are
  untouched. Add API/browser regression tests, including replacement races.
- Prepare offline CI, Ruff correctness checks and measured backend coverage.
- Add24 labelled EN/VI synthetic cases, Mock evaluation, gated Gemini runner and
  a new-file-only demo seed. Mock algorithm itself is unchanged.
- Add MIT, refresh English README and synchronize INVEST/IA/C4/ERD/OpenAPI/UML,
  security/evaluation evidence and handoff. No module, stack or tier added.
- Two hardening review rounds found/fixed seed SQLite URL aliasing (P1) and
  mismatched smoke-DB cleanup (P2), each with a regression test.

## 3. External findings RV-01–RV-07

Authoritative definitions and acceptance are preserved in
[EXTERNAL_REVIEW_FINDINGS.md](EXTERNAL_REVIEW_FINDINGS.md), supplied by Owner on
2026-12-07 from ChatGPT Independent Static Source Review of baseline3785a23.

| Finding | Disposition | Source / acceptance check |
|---|---|---|
| RV-01 Medium — precision | RESOLVED locally | ticketId.ts + App/API/string types, five Node tests and signed-64 API/browser tests; exact or safely refused |
| RV-02 Medium — ID reuse | RESOLVED locally | New-DB AUTOINCREMENT/nonreuse tests; old-DB residual explicitly accepted by Owner's finding definition |
| RV-03 Medium — CI | RESOLVED implementation | Backend/frontend tests, Ruff, tsc/build in workflow; hosted execution NOT VERIFIED |
| RV-04 Low — docs/demo | RESOLVED locally | README clean setup/unpublished-state disclosure; safe seed; clean-source-copy evidence |
| RV-05 Low — Mock quality | PARTIALLY RESOLVED | Dataset/evaluation/reporting done; English/VI improvements and LOW generation NOT MET |
| RV-06 Low — lint/coverage | RESOLVED locally | Ruff PASS, measured scoped statement/branch coverage with explicit gaps below |
| RV-07 Low — license | RESOLVED locally | MIT LICENSE matches Owner decision; not yet published |

**Do not claim7/7 closed.** RV-05's unchanged English keyword algorithm emits only
HIGH/MEDIUM and slices title+description to300 characters. Keeping Feature Freeze
means no fix here. Owner approval must distinguish publication for review from
acceptance of this remaining quality finding or approval for a later change.

## 4. Test evidence and provenance

Results below were executed during hardening on **2026-12-06**, Windows,
Python3.13.9 / Node26.14.0 / npm11.21.3. Source hashes were revalidated on
2026-12-07. No test/build/UI rerun is claimed in this documentation-only task.

| Check | Recorded result |
|---|---|
| Full backend suite | 84 PASS, root8.89s;42 unit-directory +42 integration-directory cases |
| Baseline regressions | All69 retained;43 test function/decorator ASTs unchanged except a separate unused import removal |
| Independent final review | 84 PASS7.40s;5 Node tests, tsc/build and Ruff PASS; no new verified finding |
| Clean source copy/new venv | Requirements install PASS;84 PASS8.15s |
| Frontend | 5 Node tests PASS; TypeScript strict check PASS; Vite build26 modules PASS |
| Ruff | PASS; E9/F63/F7/F82/F401/F811/F821, not comprehensive frontend/style lint |
| Browser | Chrome headless26 groups PASS:10 original+11 enhancement+5 exact-ID;0 JS exceptions |

Browser evidence uses an isolated empty Mock DB and private8003/5176 ports:
CRUD, search/filter/sort/paging, KPI synchronization, state/error recovery,
mobile overflow, toasts, text rendering, deletion and adjacent large-ID mutations.
It does not prove a current running server, hosted deployment or Live Gemini.

Portable evidence: [PORTFOLIO_TEST_EVIDENCE.json](PORTFOLIO_TEST_EVIDENCE.json).
Frozen hashes: [PORTFOLIO_SOURCE_SNAPSHOT.json](PORTFOLIO_SOURCE_SNAPSHOT.json).
Raw reports remain ignored under artifacts/ and are not candidates for publication.

### Coverage detail and untested paths

coverage7.18.0, branch=true, source=backend/app only. No frontend or all-script
coverage claim; dev-script tests run but are excluded from this app metric.

| Metric | Covered / total | Percentage |
|---|---|---|
| Statements | 465/484,19 missed | 96.07% |
| Branch arcs | 59/66,7 missed | 89.39% |
| Combined coverage.py result | 524/550 | 95.27% |

Seven unexecuted branch arcs from the actual coverage JSON:

| File under backend/ | Arc | Untested behavior |
|---|---|---|
| app/database.py | 10→11 | Reject non-SQLite database URL |
| app/repositories/tickets.py | 77→78 | Category code exists in DTO but seeded DB category is missing; safe503 |
| app/schemas/tickets.py | 58→63 | PATCH before-validator receives a non-dict rather than ordinary JSON object |
| app/services/ai/classifiers.py | 111→112 | Provider APIError408/504 translated to AI_TIMEOUT504 |
| app/services/ai/classifiers.py | 132→133 | build_classifier factory selects Gemini; direct fake adapter tests do not cover this factory arm |
| app/services/tickets.py | 37→38 | Ticket disappears between initial PATCH read and repository update result |
| app/services/tickets.py | 51→52 | Classifier advertises unsupported classification_source; safe invalid-output handling |

All19 missed statements, including exception handlers outside those branch arcs:

| File under backend/ | Missing lines | Meaning |
|---|---|---|
| app/database.py | 11 | Non-SQLite configuration rejection |
| app/main.py | 49 | Generic Starlette HTTPException safe response |
| app/repositories/tickets.py | 68–70,78,87–89,96–98 | create/update/delete exception rollback/rethrow, missing category configuration |
| app/services/ai/classifiers.py | 107,112,118–119,133 | AppError passthrough, API timeout status, unexpected-provider exception, Gemini factory arm |
| app/services/tickets.py | 38,52 | PATCH race missing result and invalid classifier source |

These paths are **NOT VERIFIED by the measured suite**; no tests are added during
Feature Freeze. Existing timeout/rollback/error tests do not imply every variant
above is exercised. Coverage thresholds are not a correctness/security guarantee.

## 5. AI Evaluation — actual accuracy and every error

24 synthetic author-labelled requests,12 English/12 Vietnamese, balanced categories
and expected LOW/MEDIUM/HIGH. Dataset SHA-256:
`5979b12a7ae63a4dd959f6a806a86143ae1a371097f76400e7cc5ddd26a6d384`.
Dataset and raw evaluation digest agree. These are dataset label-match accuracies,
not independently annotated production performance or Gemini accuracy.

| Metric | English | Vietnamese | All cases |
|---|---|---|---|
| Valid structured result | 12/12 | 12/12 | 24/24,100% |
| Category Accuracy | 12/12,100% | 3/12,25% | 15/24,62.5% |
| Priority Accuracy | 8/12,66.67% | 4/12,33.33% | 12/24,50% |
| Both correct | 8/12,66.67% | 1/12,8.33% | 9/24,37.5% |

9 category errors,12 priority errors,15 cases with at least one wrong label:

| Case | Expected Category / Priority | Predicted Category / Priority | Wrong field(s) |
|---|---|---|---|
| EN01 | BILLING / LOW | BILLING / HIGH | Priority; negated "Nothing is blocked" still triggers HIGH |
| EN04 | ACCOUNT / LOW | ACCOUNT / MEDIUM | Priority |
| EN07 | TECHNICAL / LOW | TECHNICAL / MEDIUM | Priority |
| EN10 | OTHER / LOW | OTHER / MEDIUM | Priority |
| VI01 | BILLING / LOW | OTHER / MEDIUM | Both |
| VI02 | BILLING / MEDIUM | OTHER / MEDIUM | Category |
| VI03 | BILLING / HIGH | OTHER / MEDIUM | Both |
| VI04 | ACCOUNT / LOW | OTHER / MEDIUM | Both |
| VI05 | ACCOUNT / MEDIUM | OTHER / MEDIUM | Category |
| VI06 | ACCOUNT / HIGH | OTHER / MEDIUM | Both |
| VI07 | TECHNICAL / LOW | OTHER / MEDIUM | Both |
| VI08 | TECHNICAL / MEDIUM | OTHER / MEDIUM | Category |
| VI09 | TECHNICAL / HIGH | OTHER / MEDIUM | Both |
| VI10 | OTHER / LOW | OTHER / MEDIUM | Priority |
| VI12 | OTHER / HIGH | OTHER / MEDIUM | Priority |

Correct on both labels: EN02,EN03,EN05,EN06,EN08,EN09,EN11,EN12,VI11.
Full synthetic text is in [evaluation/tickets.json](../evaluation/tickets.json).
Mock has no LOW branch; Vietnamese requests fall through to OTHER/MEDIUM.
Summaries pass shape/length checks, not semantic quality evaluation. No algorithm
change, benchmark tuning, Live call or quota usage occurs in this task.
Gemini evaluation and full API→DB→UI persistence remain **NOT VERIFIED**. Historical
one-request adapter PASS is a limited prior check, not an E2E/quality result.

## 6. Security findings and residual risks

- Hardening P1 seed URL-query alias and P2 mismatched smoke cleanup are fixed in
  frozen source and regression-tested. No Owner DB used for reproduction.
- Final-preparation known-pattern scan of106 Git-visible current files and88
  reachable history blobs:0 findings. All43 candidates checked for credential/
  database/runtime paths and symlinks. No real .env/credential content was read.
- No candidate is an actual credential, database, binary runtime artifact,
  node_modules, build output or raw private report. Synthetic data and redacted
  portable evidence JSON are intentionally reviewable. Filenames referring to
  ignored DBs in documentation are not database payloads.
- .gitignore protects real env/credentials, DBs/SQLite sidecars, artifacts/, caches,
  coverage output, node_modules and dist. No ignored file is force-added.
- Last dependency audit is dated2026-12-06: OSV59 pinned Python/dev packages0
  advisories, npm audit0, pip check PASS. Not a fresh registry audit on2026-12-07.
- Strict DTOs/enums/bounds, bound ORM queries, escaped literal search, FK enforcement,
  safe HTTP errors and React text rendering remain unchanged.
- Residuals: pattern scanning cannot detect every secret; no auth/production
  assurance; missing coverage paths; old-browser unsafe-ID refusal; legacy ID reuse;
  Mock's RV-05 shortcomings; unverified Live semantic/prompt-injection resistance.
  Gemini, if separately approved, sends title/description to an external provider.
- No new noreply identity is configured. Owner must confirm it before commits;
  existing Git history is not rewritten or claimed to have been anonymized.

## 7. Existing DB limitation and handling

New DBs allocate nonreused committed generated Ticket IDs. create_all does not
modify old tables; old URLs can still refer to a replacement after a highest-ID
delete. Restarting the app or copying the new model does not migrate existing DBs.
The Owner explicitly accepts this residual for RV-02 and forbids real DB migration.

After a separate approval only: identify target/writers, verified SQLite backup,
rehearse on a copy, transactionally rebuild preserving IDs/constraints/data,
verify high-water mark/sqlite_sequence, row digests, integrity_check and
foreign_key_check, then Owner-reviewed maintenance/rollback. Deleted historical
IDs cannot be reconstructed reliably from current rows. Do not reset/delete DBs.
See [ID_MIGRATION_DECISION.md](ID_MIGRATION_DECISION.md); no migration runs here.

## 8. Clean-clone readiness and Actions

Local clean-source copy excluded env files, DBs and node_modules. New venv install,
84 tests/coverage and separate frontend npm ci/5 tests/tsc/build passed. It was a
Windows source copy of57 relevant files, not a published remote clone. README
explains optional24-case seed, persistence, free/private ports and Mock setup.
An approved feature-branch clone, Ubuntu and Node24 execution are NOT VERIFIED.

Workflow [.github/workflows/ci.yml](../.github/workflows/ci.yml):

- push main/fix/**, pull_request, workflow_dispatch; **an approved push to this
  feature branch will trigger CI**, using GitHub Actions resources, not Gemini.
- Ubuntu, Python3.13 backend job15-minute limit; Node24 frontend job10-minute limit.
- Backend locked install, Ruff, publishable-tree pattern scan, pytest/branch
  coverage report with combined80% floor, offline Mock evaluation.
- Frontend npm ci, npm test, strict TypeScript and production build.
- contents:read, checkout persist-credentials:false, full pinned Actions SHAs,
  cancellation of superseded runs; no secret input, deployment or privileged PR trigger.
- Hosted CI result/badge status remains NOT VERIFIED until a real run completes.

## 9. Complete intended commit inventory

Status is local Git state, not staging. **M=modified tracked; NEW=untracked**.
Groups describe the proposed commits below; no git add or commit has run.

| Status | Path | Group | Purpose |
|---|---|---|---|
| NEW | .github/workflows/ci.yml | 2 | Offline least-privilege CI |
| M | .gitignore | 2 | Ignore lint/coverage output |
| NEW | LICENSE | 3 | Owner-approved MIT |
| M | README.md | 3 | Reproducible portfolio setup and truthful evidence |
| M | backend/app/models/entities.py | 1 | New-DB Ticket AUTOINCREMENT |
| NEW | backend/requirements-dev.txt | 2 | Pinned coverage/Ruff |
| M | backend/tests/integration/test_concurrency.py | 1 | Remove unused import only |
| NEW | backend/tests/integration/test_portfolio_ids.py | 1 | ID/API/nonreuse/legacy regressions |
| NEW | backend/tests/unit/test_portfolio_tools.py | 2 | Seed/evaluation/smoke safety tests |
| NEW | docs/AI_EVALUATION_REPORT.md | 3 | Measured Mock and gated Live procedure |
| NEW | docs/EXTERNAL_REVIEW_FINDINGS.md | 3 | Owner-supplied RV definitions and disposition |
| NEW | docs/FINAL_RELEASE_REVIEW_PACKET.md | 3 | This review/approval packet |
| M | docs/GEMINI_LIVE_SETUP.md | 3 | Private isolated Live setup, approval required |
| M | docs/HANDOFF.md | 3 | Current Git Approval Gate |
| NEW | docs/ID_MIGRATION_DECISION.md | 3 | New/legacy DB boundary |
| NEW | docs/PORTFOLIO_HARDENING_PLAN.md | 3 | Approved hardening design |
| NEW | docs/PORTFOLIO_HARDENING_REPORT.md | 3 | Historical implementation/review evidence |
| NEW | docs/PORTFOLIO_SOURCE_SNAPSHOT.json | 3 | Frozen74-file source hashes |
| NEW | docs/PORTFOLIO_TEST_EVIDENCE.json | 3 | Redacted synthetic portable evidence |
| M | docs/PROGRESS.md | 3 | Preparation checkpoint |
| M | docs/TEST_REPORT.md | 3 | Dated testing/coverage evidence |
| M | docs/architecture.md | 3 | C4/component boundary consistency |
| M | docs/class-diagram.md | 3 | Backend/frontend ID distinction |
| M | docs/erd.md | 3 | New-DB allocation detail |
| M | docs/openapi.yaml | 3 | Numeric ID handling description, same contract |
| M | docs/requirements.md | 3 | ID acceptance/traceability |
| M | docs/sequence-diagrams.md | 3 | Exact-ID sequence |
| M | docs/uiux.md | 3 | Same IA, safe ID/browser behavior |
| NEW | evaluation/tickets.json | 2 |24 labelled synthetic EN/VI cases |
| M | frontend/package.json | 1 | Node test and typecheck scripts |
| M | frontend/src/App.tsx | 1 | Exact route ID |
| M | frontend/src/pages/TicketDetailPage.tsx | 1 | String ID view model |
| M | frontend/src/services/api.ts | 1 | Lossless ID parsing/paths |
| NEW | frontend/src/services/ticketId.ts | 1 | Signed-64 parser/validator |
| M | frontend/src/types/ticket.ts | 1 | Internal string ID |
| NEW | frontend/tests/ticketId.test.mjs | 1 | Five precision/safety tests |
| NEW | pyproject.toml | 2 | Ruff and scoped coverage configuration |
| M | scripts/audit_dependencies.py | 2 | Include pinned dev tools in audit |
| NEW | scripts/evaluate_ai.py | 2 | Offline default, explicit Live budget gate |
| NEW | scripts/portfolio_id_ui_smoke.py | 2 | Exact-ID browser/safe cleanup |
| NEW | scripts/scan_secrets.py | 2 | Redacted known-pattern checks |
| NEW | scripts/seed_demo.py | 2 | New-file-only synthetic DB seed |
| M | scripts/ui_smoke.py | 2 | Isolated screenshot output override |

Group sizes:10 source/ID files,12 CI/tooling files,21 license/docs/evidence files.
All are explicit whitelist candidates; no blanket git add, force-add, reset or
history rewrite is proposed. Unchanged tracked screenshots are already on the
baseline; no new binary screenshots or Owner data are added by this work.

## 10. PASS / FAIL / NOT VERIFIED

| Result | Items |
|---|---|
| PASS | Required baseline/branch;74 frozen hashes;84 backend+5 frontend tests (dated evidence); lint/tsc/build;26 UI groups; measured coverage/evaluation; safe seed; security candidate/history checks; workflow implementation; local RV-01/02/03/04/06/07 acceptance |
| FAIL / acceptance NOT MET | RV-05 improved English/VI behavior and LOW generation; Mock remains English keyword HIGH/MEDIUM/truncated summary.15/24 cases have a wrong label. This is a verified residual, not a test-run failure |
| PARTIALLY RESOLVED | RV-05 dataset/evaluation/reporting met, behavior changes not met |
| NOT VERIFIED | Hosted CI; actual published feature-branch clone; Linux/Node24; Gemini evaluation/full E2E; semantic summary/injection robustness;7 untested branch arcs; production/load/exhaustive accessibility |
| OWNER-GATED / not performed | Any existing-DB migration, new noreply identity, staging/commits/push/PR/merge/tag/release, Live calls/quota |

## 11. Proposed commit/push and direct GitHub review — approval required

1. Owner reviews this43-file whitelist and RV-05 residual, confirms whether to
   publish the frozen candidate **for review**, and supplies the exact confirmed
   GitHub noreply identity/name before any commit. Do not send credentials/tokens.
2. Recheck branch/HEAD/index, frozen source hashes, candidate list and remote tip.
   Stop for unexpected files, moved baseline or an existing divergent feature
   branch. Rerun redacted scans/checks on the exact staged contents before commit.
3. Explicitly stage Group1 (10 files), inspect staged diff/check, then create:
   `fix: preserve signed-64 ticket identifiers and prevent new-db ID reuse`.
4. Stage Group2 (12 files), inspect, then create:
   `ci: add offline checks and reproducible portfolio tooling`.
5. Stage Group3 (21 files), inspect, then create:
   `docs: prepare portfolio review packet and add MIT license`.
   Use only Owner-confirmed noreply identity for author/committer, preferably
   per-command configuration; never silently fall back to an existing identity.
6. Verify final clean tree, commit SHAs/identity and aggregate diff against the
   baseline. With explicit push authorization, push only
   `fix/v1.0.0-portfolio-hardening` to origin; no force push or main update.
   This will activate the prepared workflow; no API key is configured for CI.
7. Verify remote feature SHA equals local tip, record the real CI run URL/results,
   then provide exact baseline/head SHAs and packet to ChatGPT GitHub review.
   Proposed compare URL (not yet available):
   https://github.com/ngotuna23a/AiTicketManager/compare/3785a23d89017122ba52dcf525c1989dff0f6f07...fix/v1.0.0-portfolio-hardening
8. GitHub reviewer checks all seven RVs, the two tooling fixes, coverage omissions,
   all wrong-label cases and residual gates. RV-05 stays open unless behavior is
   later fixed under separate authorization. PR creation requires approval too;
   direct feature-branch/compare review needs no merge or release.

No action in this proposal has been executed. **STOP at Git Approval Gate.**
