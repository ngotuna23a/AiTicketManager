# Gemini Live End-to-End Verification

Date: **2026-12-08, Asia/Bangkok**. Verified application HEAD:
`735e3cf59a9c93a77e0f94984d969ed7a4bab204`.
Owner approved exactly **one Live Gemini request**, synthetic input only,
AI_MAX_ATTEMPTS=1, no retry/fallback, new test DB/ports and cleanup afterward.

## Result — FAIL, no retry

The sole UI Classify action received **HTTP504** from the application. The SDK
HTTP response hook independently recorded **HTTP504 on the Gemini request**.
This is an upstream/gateway timeout observation, not proof of an invalid key,
quota problem, model configuration error or successful authentication. Raw
provider messages, headers, credentials and model configuration values were not
printed or included in the report.

**Budget consumed:1/1 outbound attempt. Remaining budget:0.** Testing stopped
immediately after this failed request; no additional classify, retry or fallback.
Only cleanup, safe local evidence checks and documentation followed. Existing
Offline MVP PASS and historical limited adapter PASS do not establish current
Live E2E readiness. **STOP at Final Release Approval Gate.**

## Acceptance status

| Check | Status | Evidence / limit |
|---|---|---|
| Required HEAD / Feature Freeze | PASS | Clean735e3cf verified before test; no application/test/config source changes |
| New isolated environment | PASS | New DB under ignored artifacts/; unused8007 API,5180 UI,9233 Chrome ports; no Owner DB access |
| Synthetic creation from UI | PASS | One synthetic Ticket created in actual React UI, then read through API; initial OPEN and null AI metadata |
| Live classify request | FAIL | One actual UI click; API504, provider HTTP hook504 |
| Gemini authentication | NOT VERIFIED | No successful provider response;504 alone cannot prove key acceptance or rejection |
| Live structured output | NOT VERIFIED | No valid classification result received; not a demonstrated schema defect |
| Classification API → Database → UI | NOT VERIFIED | Classify failed before any successful output could be checked; creation flow alone is insufficient |
| Reload persistence | NOT VERIFIED | Skipped after failure |
| Persistence after backend restart | NOT VERIFIED | Skipped after failure; backend stopped for cleanup only |
| Human review/edit | NOT VERIFIED | Skipped after failure; no new Live request |
| Request cap / attempts / fallback | PASS |1 UI intent,1 app classify intent,1 provider HTTP attempt; max attempts1; no fallback |
| Secret containment | PASS within observed capture | No key/model values in capture, logs disabled/controlled,0 known secret-pattern findings; actual .env metadata unchanged |
| Test-server cleanup | PASS | All owned frontend/backend/Chrome processes stopped; ports8007/5180/9233 no longer listening |
| Commit/push/main/migration/tag/release | NOT PERFORMED | Not authorized; unchanged HEAD, documentation-only working-tree changes |

## Safe setup and request controls

The backend loaded the existing private local configuration using Uvicorn
--env-file. The assistant did not inspect credential-file contents or print/hash
the API key. Runtime readiness exposed only key/model-configured booleans.
Process overrides selected GEMINI mode, AI_MAX_ATTEMPTS=1, finite30-second timeout,
the new SQLite file and matching CORS origin; the actual .env was not rewritten.
Only .env file metadata was compared before/after, not its secret contents.

The frontend used a temporary ignored Vite configuration with envDir:false and
only the test API URL exposed. Inherited VITE/GEMINI/GOOGLE settings were excluded
from its child environment. Provider headers/payload errors were not logged.

Ignored test-only wrappers surrounded the **unchanged real GeminiClassifier**:

- Atomic one-shot classifier marker before delegation.
- Atomic HTTP request marker at the SDK transport hook; only the pinned Gemini
  generateContent POST was allowed, redirects disabled.
- Persistent browser fetch guard and one Classify click call site.
- MockTransport/fake-fetch preflight proved second-call blocking with0 Live calls.

These guards did not simulate the Live result or alter production business logic.
The physical attempt counter was consumed before transport dispatch. A response
was received with504; no response body/credential values were copied to evidence.
The markers remain spent; do not rerun the harness or create a new budget without
separate Owner authorization.

## Synthetic input

Title: **Synthetic duplicate subscription charge**

Description: Synthetic demo only: the subscription was charged twice. Please
review the duplicate invoice and refund the extra charge. Access remains
available and this is a normal support request.

No personal/customer information was used. Intended category was BILLING; Category,
Priority, Summary, classification_source=GEMINI, classified_at and unchanged status
could not be accepted because classification failed. No semantic or accuracy
claim is made from this one unsuccessful example.

## Evidence and cleanup

Portable sanitized record: [GEMINI_E2E_EVIDENCE.json](GEMINI_E2E_EVIDENCE.json).
Test-only scaffold, budget markers and synthetic DB remain in ignored
artifacts/gemini-e2e-735e3cf-owner1/. No real credentials were copied there.
No screenshots of a successful classification exist because the test failed;
successful UI/persistence/edit evidence must not be inferred.

All processes started by this session were terminated in the harness finally
block. Existing servers were not stopped; test DB was not an Owner database.
Known-pattern checks observed no leakage, but do not constitute a general secret
detection guarantee. Source/API/schema/stack and both frozen evaluation datasets
remain unchanged. No release readiness claim beyond the Offline MVP is added.

Any further Live verification needs a **new explicit request budget** from Owner.
This report authorizes no retry, key/configuration edits, additional model call,
Git publication, migration or v2 work.
