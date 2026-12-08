# Current evaluation pointer — 2026-12-07

Latest local RV-05/08/09 results, unchanged baseline Before/After and blind holdout
provenance are in [FINAL_AI_QUALITY_REPORT.md](FINAL_AI_QUALITY_REPORT.md) and
[FINAL_AI_QUALITY_EVIDENCE.json](FINAL_AI_QUALITY_EVIDENCE.json). This document's
dated Mock results below describe the old13b91d1 algorithm, not current rules.
Gemini approval/budget procedure below remains applicable; no Live evaluation ran.

---
## Historical evaluation before AI remediation

# AI quality evaluation

Date: 2026-12-06. **Mock evaluated; Gemini NOT VERIFIED.** No Live calls or quota
used in Portfolio Hardening. Evaluation never accesses an application database.

## Dataset and method

`evaluation/tickets.json`: 24 entirely synthetic support requests, 12 English and
12 Vietnamese. Each language has 3 cases per category (BILLING/ACCOUNT/TECHNICAL/
OTHER), one LOW/MEDIUM/HIGH each. Labels were authored before running evaluation:
HIGH means broad outage/blocked work/urgent financial impact; LOW is nonblocking
information or cosmetic work; MEDIUM is an ordinary actionable issue. They are
project acceptance examples, not independently annotated production ground truth.

The unchanged MockClassifier was evaluated once on all 24 inputs. Strict
ClassificationResult validation checks each output. A malformed/failed output
counts as incorrect, never silently omitted. Report includes expected/predicted
fields, match flags, synthetic summary, latency and dataset SHA-256. Repeatable:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider mock --output artifacts/ai-evaluation-mock.json
```

| Metric | English | Vietnamese | Total |
|---|---|---|---|
| Schema-valid outputs | 12/12 | 12/12 | 24/24 (100%) |
| Category label match | 12/12 | 3/12 | 15/24 (62.5%) |
| Priority label match | 8/12 | 4/12 | 12/24 (50%) |
| Both labels match | 8/12 | 1/12 | 9/24 (37.5%) |

These are **measured dataset label matches**, not Gemini accuracy or a general
AI-quality claim. Mock is an English keyword demonstration, returns only MEDIUM
or HIGH, and cannot reliably interpret Vietnamese or negation. For example,
"Nothing is blocked" triggers HIGH. Vietnamese technical/account/billing cases
fall through to OTHER; only the three actual OTHER cases match category.
No keyword changes were made to inflate this evaluation.

Summary quality is only schema/length/nonblank validation; semantic correctness,
helpfulness, multilingual faithfulness and injection resistance are NOT VERIFIED
by this dataset. Timings are local observations, not a latency SLA. No statistical
significance, train/test split, adversarial coverage or production benchmark claimed.

## Gemini runner — prepared, not executed

`scripts/evaluate_ai.py` defaults to mock. Gemini refuses execution unless BOTH
`--provider gemini --allow-live` and an explicit `--limit N` are supplied. API key
and model come from process environment; the runner never loads `.env`. Each case
uses the existing finite-timeout adapter with **one attempt**, no fallback. Reports
stay under ignored artifacts/ and never contain keys/raw exception/provider errors.
Failures are sanitized and counted; the runner exits nonzero for invalid outputs.

After a **separate Owner approval** of provider/model, synthetic payload, request
budget and quota/billing exposure, the Owner may run locally:

```powershell
# NOT authorized at the present gate. Configure secrets privately first.
.\.venv\Scripts\python.exe scripts/evaluate_ai.py --provider gemini --allow-live --limit 1 --output artifacts/ai-evaluation-gemini.json
```

Start with one request. A full 24-case run requires approval for 24 requests;
re-running also consumes quota. Never infer successful evaluation from readiness
or the historical one-request adapter PASS. Review every prediction and summary,
report failures, per-language and joint matches, exact model and dataset version.

## Live end-to-end verification — Owner approval pending

1. Owner explicitly approves **one additional classify request** for a synthetic
   Ticket (separate from evaluation budget), confirms model access/quota and that
   title/description will leave the machine for Google's Gemini Developer API.
2. Use a private backend terminal with process key (Read-Host -AsSecureString;
   never paste a literal key into shell history/chat). See GEMINI_LIVE_SETUP.md.
   Use a NEW disposable DB and free ports/CORS origin, not the Owner database or
   active 8000/5173 servers. No need to stop existing servers. Start with
   AI_MODE=gemini, AI_MAX_ATTEMPTS=1, finite timeout; frontend VITE_API_BASE_URL only.
3. Create one synthetic invoice Ticket. Confirm its initial null AI metadata and
   OPEN status; click Classify exactly once. Expect validated category/priority/
   summary, classification_source=GEMINI and UTC classified_at. Never log headers.
4. Reload and GET detail, confirm persisted values and unchanged status. Restart
   only that private server on the same disposable DB; confirm persistence again.
   Capture redacted/synthetic evidence, request count and sanitized failures.
5. Human-review labels, edit priority/category and verify persistence. Do not retry
   automatically on failure or increase budget. Return to mock/clear temporary key
   from the private process; retain or remove test data only by Owner decision.

Current live status: historical limited synthetic adapter **PASS** (see prior
FINAL_REVIEW_REPORT/GEMINI_LIVE_SETUP), full live API→DB→UI persistence and this
Gemini evaluation **NOT VERIFIED**. Offline SDK transport/error/strict-validation
tests pass but do not prove provider availability, billing or semantic safety.
