# Owner acceptance and final delivery

Owner accepted the measured Mock residual limitations, including all holdout
misclassifications and HIGH→MEDIUM misses, and approved RV-05/08/09 feature-branch
publication/offline CI. The bounded local dispositions below stand; this does not
turn synthetic baseline100% into a general accuracy claim. Feature Freeze remains:
no further algorithm optimization or feature addition during delivery.

Review the exact delivered SHA and Actions result supplied in the final delivery
response. The dated local/unpublished/Git Approval Gate statements below describe
the earlier checkpoint. **STOP at External Final Review Gate.** No main merge,
migration, force push/history rewrite, tag/release or Live API is authorized.

---
## Remediation disposition before publication approval

# Current AI remediation disposition — 2026-12-07

Owner's external review of `13b91d1f18a3b5ca07e3a8338fb4787ad78ba3e4`
was CONDITIONAL PASS: RV-01/02/03/04/06/07 resolved, RV-05 partial. Owner then
authorized bounded RV-05/08/09 remediation, lifting the earlier Feature Freeze
only for this scope. Current changes are local/uncommitted; no new Git approval.

| ID | Current local disposition | Acceptance / evidence | Residual |
|---|---|---|---|
| RV-05 | RESOLVED within authorized bounded-rule scope | Deterministic EN/VI word/phrase rules; LOW/MEDIUM/HIGH; common negation, conflict/context handling; extractive preview; unchanged24-case baseline and independent24-case holdout; actual Before/After metrics; two review/fix rounds | Holdout final Category16/24,Priority14/24,Joint10/24;14 cases still have wrong labels. Not universal language understanding, LLM or production triage |
| RV-08 | RESOLVED locally | Removed joint_correct<24; verify row/count/language consistency and known perfect/mixed/invalid fixture outputs. Perfect prediction no longer fails the test | This is the one existing test function intentionally changed; other54 baseline test functions unchanged |
| RV-09 | RESOLVED locally | Default output selected by provider: ai-evaluation-mock.json / ai-evaluation-gemini.json; explicit output supported and tested; live approval/limit gates preserved | Same-provider repeated runs still use their own default; use explicit distinct outputs for baseline vs holdout |

RV-08 source: backend/tests/unit/test_portfolio_tools.py. Acceptance: evaluation
tests check correct metrics, not require a classifier to make mistakes.
RV-09 source: scripts/evaluate_ai.py. Acceptance: provider-specific default reports
cannot accidentally overwrite the other provider's default; keep approval and
request-budget gates. These two findings were supplied by Owner with the final
remediation brief; no additional severity is inferred.

Local checks:119 backend tests,5 frontend tests,lint/TypeScript/build and32 Chrome
workflow groups PASS; combined app coverage95.83%. Four verified independent review
findings fixed within2/2 rounds. Baseline100% and holdout66.67%/58.33%/41.67% are
small synthetic dataset matches, not Gemini or production accuracy. First-after
holdout results are retained separately; final rescoring is diagnostic.

See [FINAL_AI_QUALITY_REPORT.md](FINAL_AI_QUALITY_REPORT.md) and
[portable evidence](FINAL_AI_QUALITY_EVIDENCE.json). Earlier mapping/dispositions
below are archived checkpoints. Remote13b91d1 still contains the earlier partial
implementation until separately approved publication. **STOP at Git Approval Gate.**

---
## Archived original external review mapping

# External Independent Review Findings

Recorded: 2026-12-07 (Asia/Bangkok). Supplied by Owner during Final Review
Preparation. Source: **ChatGPT Independent Static Source Review**.
Review baseline: `3785a23d89017122ba52dcf525c1989dff0f6f07`.

This is the authoritative RV mapping; it was not defined in the repository before
this task. Status below is assessed against current source, configuration and
dated test evidence, not inherited from earlier report conclusions. Local
resolution does not mean a change has been published to GitHub.

## Original findings and acceptance

### RV-01 — Medium: Identifier Precision

Backend supports signed 64-bit IDs, while frontend JavaScript Number can lose
precision above Number.MAX_SAFE_INTEGER. Original locations:
backend/app/controllers/tickets.py, frontend/src/App.tsx,
frontend/src/types/ticket.ts and frontend/src/services/api.ts.

Acceptance: frontend handles valid IDs exactly or safely refuses IDs it cannot
represent exactly; regression tests are present.

### RV-02 — Medium: SQLite ID Reuse

INTEGER PRIMARY KEY without AUTOINCREMENT can reuse the highest deleted ID,
allowing an old URL to target a different Ticket. Location:
backend/app/models/entities.py.

Acceptance: new DBs do not reuse deleted IDs; regression tests exist. Unmigrated
old DBs are accepted as a residual limitation; no unauthorized real DB migration.

### RV-03 — Medium: Missing CI

Baseline had no GitHub Actions workflow.

Acceptance: CI automatically runs backend tests, frontend tests, lint, TypeScript
and build, without an API key or Live calls. Distinguish workflow implementation
PASS from hosted execution NOT VERIFIED.

### RV-04 — Low: Documentation Consistency

README contained stale Git state and referred to 24 local demo Tickets absent
from GitHub.

Acceptance: repository-appropriate README, clean-clone Quickstart and safe
synthetic demo seed script.

### RV-05 — Low: Mock Classification Quality

Mock used only English keywords, emitted HIGH/MEDIUM and summarized by truncation.
Location: backend/app/services/ai/classifiers.py.

Acceptance:

- Improve English and Vietnamese support.
- Support LOW, MEDIUM and HIGH.
- Provide a synthetic evaluation dataset.
- Report actual Category Accuracy, Priority Accuracy and misclassified cases.
- Do not claim Gemini accuracy without Live evaluation.

### RV-06 — Low: Missing Lint and Coverage

Baseline lacked lint configuration and measured coverage.

Acceptance: lint tool, coverage configuration, actual measured results and an
explicit coverage scope.

### RV-07 — Low: Missing LICENSE

Public baseline had no LICENSE.

Acceptance: MIT License as approved by Owner.

## Current disposition

| ID | Disposition | Direct implementation/evidence | Remaining condition |
|---|---|---|---|
| RV-01 | RESOLVED locally | ticketId.ts preserves JSON source tokens and validates decimal signed-64 strings; App/API/types no longer coerce IDs through Number; five Node tests, signed-64 API tests and exact-ID browser smoke | Old browsers safely refuse unsafe IDs; remote review pending |
| RV-02 | RESOLVED locally | Ticket sqlite_autoincrement=True; test_deleted_ids_not_reused_in_new_database and replacement-race test; legacy-DDL preservation test | Old DB migration remains explicitly unapproved; accepted residual under this finding |
| RV-03 | RESOLVED (workflow implementation) | .github/workflows/ci.yml has pytest/coverage, Ruff, frontend npm test, tsc and build; mock mode, empty key/model, read-only permissions, pinned Actions | Hosted CI NOT VERIFIED until approved push/run |
| RV-04 | RESOLVED locally | README documents unpublished local candidate, new-file-only seed and clean setup; seed rejects existing files/SQLite companions/query aliases; clean-source-copy evidence PASS | Published clean clone and Linux/Node24 execution NOT VERIFIED |
| RV-05 | PARTIALLY RESOLVED | 24-case EN/VI dataset, measured evaluation and complete error list; no Gemini accuracy claim | Mock algorithm is unchanged: English keywords, no LOW, truncated summary; English/Vietnamese improvement acceptance NOT MET |
| RV-06 | RESOLVED locally | pyproject.toml Ruff/coverage configuration; pinned dev tools; lint PASS; statements96.07%, branches89.39%, combined95.27% | Backend app only; scripts/frontend not covered by this metric; seven branches untested |
| RV-07 | RESOLVED locally | Root LICENSE contains MIT text, copyright2026 ngotuna23a; matches Owner decision | Publication pending Git approval |

**6 findings resolved locally, 1 partially resolved; none declared fully closed
on GitHub.** RV-05 is not an unknown: its unmet behavior is verified in source and
measured outputs. Test PASS does not imply its quality acceptance passes. Earlier
reports saying no selected-scope failure preceded this formal external mapping.

Feature Freeze remains active. No classifier/test/configuration behavior is
changed during review preparation. Owner may approve publishing the candidate
with RV-05 explicitly open for GitHub review, or authorize a separate later fix;
this packet does not choose for the Owner or implement that fix.

See [final review packet](FINAL_RELEASE_REVIEW_PACKET.md),
[portable test evidence](PORTFOLIO_TEST_EVIDENCE.json) and
[AI evaluation](AI_EVALUATION_REPORT.md). Stop at **Git Approval Gate**.
