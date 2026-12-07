# Owner-approved final remediation delivery

Owner accepted the documented Mock residuals, including holdout accuracy and the
three expected-HIGH→MEDIUM cases, and approved publication of the14 related files
below on `fix/v1.0.0-portfolio-hardening`, starting from exact baseline
`13b91d1f18a3b5ca07e3a8338fb4787ad78ba3e4`. **Feature Freeze** applies: no algorithm,
test, evaluation dataset, API/schema or dependency changes during this delivery.

Pre-staging checks: exact14-file whitelist, seven recorded implementation/data
hashes, frozen baseline/holdout hashes, empty index and required local/remote tip
verified. Known-pattern scan:111 current files/131 history blobs,0 findings. No
real env/credential/database/runtime files are candidates; no matching secret
values are printed or ignored files force-added.

## Approved delivery whitelist

| Path | Purpose |
|---|---|
| README.md | Current candidate/setup and honest quality/gate status |
| backend/app/services/ai/classifiers.py | Previously reviewed bounded Mock remediation; Gemini unchanged |
| backend/tests/unit/test_portfolio_tools.py | RV-08 metrics and RV-09 output/gate regressions |
| backend/tests/unit/test_mock_quality.py | Bilingual/priority/context/summary regressions |
| scripts/evaluate_ai.py | Provider-specific outputs and synthetic dataset selection |
| scripts/ai_quality_ui_smoke.py | Six related browser persistence/reload cases |
| evaluation/holdout_tickets.json | Independent frozen synthetic holdout |
| docs/AI_EVALUATION_REPORT.md | Current/historical evaluation pointer |
| docs/EXTERNAL_REVIEW_FINDINGS.md | Findings disposition and accepted limitations |
| docs/FINAL_AI_QUALITY_REPORT.md | This report and delivery checkpoint |
| docs/FINAL_AI_QUALITY_EVIDENCE.json | Preserved case-level/Before/After/test evidence |
| docs/TEST_REPORT.md | Actual verification evidence |
| docs/PROGRESS.md | Delivery checkpoint |
| docs/HANDOFF.md | External Final Review handoff |

This addendum is frozen before its delivery commit/push. Exact final SHA, remote
equality/clean-tree check and actual hosted CI result are supplied after push in
the delivery response/Actions run. Pre-approval statements below are historical
remediation checkpoints. No self-referential SHA or hosted PASS is invented here.
No main merge, force push/history rewrite, database migration, tag/release or Live
request. **STOP at External Final Review Gate** after publication verification.

---
## Historical implementation and local verification report

# Final AI Quality Remediation

Date: 2026-12-07 (Asia/Bangkok). Baseline:
`13b91d1f18a3b5ca07e3a8338fb4787ad78ba3e4`.
Branch: `fix/v1.0.0-portfolio-hardening`. Initial working tree clean.
Target window:90 minutes from02:37:30 UTC. **GO WITH CONDITIONS**; stop at
Git Approval Gate, no commit/push/Live/Owner DB mutation.

## Assessment and design (before algorithm changes)

RV-05: current Mock only searches English substrings, emits HIGH/MEDIUM and
truncates title+description. RV-08 incorrectly requires joint_correct<24.
RV-09 defaults both providers to the same Mock report filename.

Keep API, schema, Gemini adapter/gates and3-tier boundaries unchanged. Use only
Python stdlib normalization, bounded lexical/phrase rules and extractive summaries.
Route primarily by title intent, then description; domain conflict uses explicit
weighted signals and stable tie-breaking. Match words/phrases, not arbitrary
substrings. EN/VI accents/case normalize consistently. Priority considers actual
work stoppage/urgency, local negation, workaround context, nonblocking informational
or cosmetic requests; ambiguous ordinary work defaults MEDIUM. HIGH actual impact
outranks LOW wording. No dataset IDs or full-ticket special cases in the classifier.

Holdout authored blind by the independent reviewer **before implementation**:
24 cases,12 EN/12 VI, frozen at2026-12-07T02:40:32.1378063Z. SHA-256:
`9233b8d0c899b3890fbd5af7def6a8042fcc2bc23bc330e2555cffc522310ae1`.
Reviewer did not read the baseline dataset or classifier/tests. Root will implement
without seeing holdout text and then score once. Preserve first-scored metrics;
do not tune to individual holdout failures. Original24-case dataset remains frozen:
`5979b12a7ae63a4dd959f6a806a86143ae1a371097f76400e7cc5ddd26a6d384`.

## Final outcome

**GO WITH CONDITIONS for local portfolio review. STOP at Git Approval Gate.**
RV-05/08/09 are implemented and locally verified;2/2 independent review/fix rounds
are complete. No verified review finding remains open. This is not a production
triage guarantee or a claim that every English/Vietnamese request is understood.
No commit, push, merge, migration, tag/release or Live request in this remediation.

## Implementation and unchanged boundaries

- Mock uses weighted word/phrase signals with title-first routing, then description,
  Unicode case/accent normalization and bounded negation. A negated title domain
  can fall through to the description. Ties have a stable documented code order.
- All LOW/MEDIUM/HIGH levels are possible. Common urgent/blockage/active-service
  assertions outrank guidance/cosmetic wording; limited workarounds, informational
  and cosmetic requests receive lower priority. Unknown/ambiguous work defaults
  MEDIUM. This remains a small lexical rule system, **not an LLM**.
- Preserve the Vietnamese distinction gấp/gặp before accent folding; bare English
  "gap" is not urgency. Unaccented Vietnamese urgency needs a recognized phrase.
- Summary is an extractive first-sentence preview, with whitespace cleanup and a
  word boundary/ellipsis when longer than300. It is not abstractive summarization.
- RV-08 replaces joint_correct<24 with row/aggregate/language consistency checks.
  Known mixed, invalid and perfect fixture predictors verify exact metric counts;
  a fully correct classifier is allowed to pass. This is the sole intentionally
  changed existing test function;54 other baseline test functions are AST-identical.
- RV-09 defaults to artifacts/ai-evaluation-mock.json or
  artifacts/ai-evaluation-gemini.json according to provider. Explicit output still
  works. --dataset supports the frozen synthetic holdout inside evaluation/.
  Compare same-provider datasets with explicit distinct output filenames.
- Gemini adapter/result DTO/factory ASTs are unchanged. Live requires --allow-live,
  explicit --limit budget and private process key/model, with one attempt. Fake
  Gemini in unit tests never invokes the SDK/network. API/OpenAPI/schema/requirements/
  frontend source and backend3-tier architecture remain unchanged; no dependency added.

## Actual Before / After evaluation

Accuracy means exact match to author-labelled synthetic examples, denominator24
including failed/invalid outputs as wrong. All evaluated Mock outputs were valid.
The baseline was already known to the implementer;100% on it is not unseen accuracy.

| Dataset / stage | Category Accuracy | Priority Accuracy | Joint Accuracy |
|---|---|---|---|
| Baseline24 Before | 15/24,62.50% | 12/24,50.00% | 9/24,37.50% |
| Baseline24 first After | 24/24,100% | 24/24,100% | 24/24,100% |
| Baseline24 final After | 24/24,100% | 24/24,100% | 24/24,100% |
| Blind holdout24 Before | 9/24,37.50% | 8/24,33.33% | 4/24,16.67% |
| Blind holdout24 first After | 15/24,62.50% | 14/24,58.33% | 10/24,41.67% |
| Holdout final diagnostic | 16/24,66.67% | 14/24,58.33% | 10/24,41.67% |

| Holdout language (final) | Category | Priority | Joint |
|---|---|---|---|
| English | 9/12,75% | 8/12,66.67% | 7/12,58.33% |
| Vietnamese | 7/12,58.33% | 6/12,50% | 3/12,25% |

The independently authored holdout existed before algorithm edits. First-after
results and algorithm hashes are preserved. Later general reviewer/QA fixes were
scored as **diagnostic rescoring**, not a new unseen holdout. Root saw error IDs/
some titles for reporting after initial scoring; no dataset/label edits or per-ID/
full-ticket classifier lookup occurred. No adjustments were made to fit individual
holdout failures. Both dataset hashes above still match their frozen bytes.

### All final holdout misclassifications

Baseline final has0 wrong-label cases. Holdout has8 category errors,10 priority
errors,14 cases with at least one wrong label. The remaining10 cases match both.

| Case | Expected Category / Priority | Predicted Category / Priority |
|---|---|---|
| HEN04 | ACCOUNT / LOW | BILLING / MEDIUM |
| HEN06 | ACCOUNT / HIGH | ACCOUNT / MEDIUM |
| HEN07 | TECHNICAL / LOW | BILLING / LOW |
| HEN09 | TECHNICAL / HIGH | TECHNICAL / MEDIUM |
| HEN10 | OTHER / LOW | BILLING / MEDIUM |
| HVI01 | BILLING / LOW | BILLING / MEDIUM |
| HVI03 | BILLING / HIGH | BILLING / MEDIUM |
| HVI04 | ACCOUNT / LOW | ACCOUNT / MEDIUM |
| HVI07 | TECHNICAL / LOW | BILLING / MEDIUM |
| HVI08 | TECHNICAL / MEDIUM | ACCOUNT / MEDIUM |
| HVI09 | TECHNICAL / HIGH | ACCOUNT / HIGH |
| HVI10 | OTHER / LOW | BILLING / MEDIUM |
| HVI11 | OTHER / MEDIUM | OTHER / LOW |
| HVI12 | OTHER / HIGH | TECHNICAL / HIGH |

Residuals include unseen domain synonyms (display-name/feedback requests), incidental
or negated domain words, and widespread impact outside recognized phrases. Three
actual expected-HIGH examples remain MEDIUM. Human review remains essential; the
classifier is not an autonomous production dispatcher. No universal accuracy,
statistical significance, semantic summary quality or Gemini accuracy is claimed.

## Verification and independent review

| Check | Actual result |
|---|---|
| Full backend |119 PASS in15.98s; independent final119 PASS in7.50s |
| Existing behavior | All84 baseline cases retained; only RV-08 test assertion changed as requested; original69 regressions retained |
| Frontend |5 Node tests, strict TypeScript, Vite build26 modules PASS |
| Lint | Ruff selected correctness rules PASS; pip check PASS; no package install |
| UI smoke |32 Chrome groups PASS:10 original+11 enhancement+5 exact-ID+6 EN/VI/three-priority persistence/reload;0 JS exceptions |
| App statements |528/547,96.53% |
| App branch arcs |69/76,90.79% |
| Combined coverage |597/623,95.83% (baseline95.27%); app only, excludes scripts/frontend |
| Review/fix |2/2 rounds complete; all4 verified review findings fixed, plus local QA normalization/navigation fixes |
| Hosted CI on this remediation |NOT VERIFIED; local uncommitted changes, no push authorized |
| Gemini Live quality/E2E |NOT VERIFIED;0 Live calls/quota used |

Final known-pattern/credential-path check:111 publishable current files and131
reachable Git-history blobs,0 findings. Actual ignored .env/credentials were not
read. Pattern scanning is not proof that every possible secret is absent. API/
schema/frontend/dependency paths have no changes against13b91d1; pip check PASS.
No security or correctness claim is inferred from coverage alone.

Round1 found3 independent general issues: global info/workaround suppressed active
outage, cosmetic wording hid functional failures, negated login title won over
refund intent. All have regressions. Local UI QA caught gặp/gấp/English-gap collision
and the new smoke's navigation precondition; both fixed. Round2 found same-clause
down/blocked+guidance suppression. Asserted-impact handling and hypothetical-guide
regressions fixed it; reviewer verified the fix within the same second round.

Private UI pair8005/5178 uses only artifacts/final-ai-smoke-20261207-a.db. Only this
task's backend was restarted after fixes; existing Owner servers/DBs were not read,
stopped or modified. Owned synthetic fixtures are cleaned after smoke. New browser
screenshots/raw logs stay under ignored artifacts/, not published asset folders.

The19 missed statements and7 missed branch arcs remain in configuration rejection,
generic HTTP error handling, repository rollback/missing-category cases, PATCH
race/invalid classifier source, and Gemini factory/error variants. No claim of
complete failure-path, semantic, prompt-injection or production/load/a11y coverage.

## Reproduction and evidence

From repo root, using installed dev dependencies:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider mock --output artifacts/final-ai-baseline-repeat.json
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider mock --dataset evaluation/holdout_tickets.json --output artifacts/final-ai-holdout-repeat.json
.\.venv\Scripts\python.exe -m ruff check .
Set-Location backend
..\.venv\Scripts\python.exe -m coverage run --rcfile=../pyproject.toml -m pytest -q
..\.venv\Scripts\python.exe -m coverage report --rcfile=../pyproject.toml
Set-Location ../frontend
npm test
npm run typecheck
npm run build
```

[FINAL_AI_QUALITY_EVIDENCE.json](FINAL_AI_QUALITY_EVIDENCE.json) contains Before,
first-after/intermediate/final metrics, case predictions, actual coverage, UI checks
and implementation/dataset hashes. Synthetic inputs:
[baseline](../evaluation/tickets.json) / [holdout](../evaluation/holdout_tickets.json).
The original historical review snapshot remains preserved, not rewritten to claim
that the newly authorized Mock code is the old reviewed implementation.

## Gate and limitations

Local functional RV-05/08/09 acceptance PASS with the holdout limitations above;
no unresolved verified review defect. Owner must separately approve any new Git
publication. The previous43-file/3-commit approval ended at13b91d1 and does not
authorize committing this remediation. Legacy DB reuse/migration restrictions and
unverified Gemini semantics remain unchanged. **STOP at Git Approval Gate.**

Core implementation, all final checks and both review/fix rounds completed within
the90-minute target (verification checkpoint03:20 UTC, start02:37:30 UTC). Final
handoff is local documentation only; no additional feature or dependency work.
