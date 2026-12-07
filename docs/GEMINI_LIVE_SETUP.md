# Gemini Live Mode — Owner-only setup

Status: offline tests **PASS**. A historical Owner-requested synthetic key check produced one validated live adapter result **PASS** after a schema compatibility fix. Live API persistence/UI, Gemini quality evaluation and quota reliability remain **NOT VERIFIED**. Current credential-file contents/mode were not inspected during Portfolio Hardening. This guide does not authorize further live calls. See AI_EVALUATION_REPORT.md for request budgets and the pending E2E gate.

## 1. Prepare a key privately

Use your own [Google AI Studio key page](https://aistudio.google.com/apikey) and project. Follow the current [Gemini API key documentation](https://aistudio.google.com/docs/api-key) for key type and API restrictions. Confirm access to a model supporting structured JSON output, quota and billing in your account. The application deliberately has no assumed live model default.

Keep the key on your local backend only. Never send it through chat, commit it to Git, put it into a `VITE_*` variable, type a literal key in a saved shell command, or include it in screenshots/logs. The app reads process environment; Uvicorn's `--env-file .env` option can load your Git-ignored backend file before app import. Google documents environment variables and private configuration storage: [API key security practices](https://support.google.com/googleapi/answer/6310037).

## Convenient local .env configuration

Open `D:\AI-Ticket-Management\backend\.env` locally in your editor. If absent, copy `.env.example` to `.env` without overwriting an existing file. The delivered local template leaves the key/model blank and AI_MODE=mock. Privately fill `GEMINI_API_KEY` and an account-verified `GEMINI_MODEL`; set `AI_MODE=gemini` only when you approve live classification. Do not put a key in the frontend file.

Start from backend cwd:

```powershell
..\.venv\Scripts\python.exe -m uvicorn app.main:app --env-file .env --host 127.0.0.1 --port 8000 --no-access-log
```

This command starts the server; classification only runs when explicitly requested. Stop/restart after editing `.env`. Existing terminal variables take precedence over file values, so use a fresh terminal if an old AI_MODE/key/model setting conflicts. The file contains plaintext secrets once you fill it: keep it private and Git-ignored. Owner-created secrets must not be read back by the agent. Switching AI_MODE back to mock does not delete a saved key; remove it locally when no longer needed.

## 2. Alternative: temporary process key after separate Owner approval

Leave existing servers/databases untouched. Choose free private ports, a NEW disposable DB and matching CORS/frontend base URL. In your own PowerShell terminal (do not paste a real key into this document or chat):

```powershell
Set-Location D:\AI-Ticket-Management\backend
$ticketGeminiKey = Read-Host 'Gemini API key (local input only)' -AsSecureString
try {
    $env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $ticketGeminiKey).Password
    $env:GEMINI_MODEL = Read-Host 'Model ID verified in your account'
    $env:AI_TIMEOUT_SECONDS = '20'
    $env:AI_MAX_ATTEMPTS = '1'
    $env:AI_MODE = 'gemini'
    # Choose an unused filename and verify ports 8004/5177 are free first.
    if (Test-Path -LiteralPath './gemini-owner-verification.db') { throw 'Choose a NEW test database filename.' }
    $env:DATABASE_URL = 'sqlite:///./gemini-owner-verification.db'
    $env:FRONTEND_ORIGIN = 'http://127.0.0.1:5177'
    ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8004 --no-access-log
}
finally {
    Remove-Item Env:GEMINI_API_KEY -ErrorAction SilentlyContinue
    $ticketGeminiKey.Dispose()
    Remove-Variable ticketGeminiKey -ErrorAction SilentlyContinue
    $env:AI_MODE = 'mock'
}
```

The key is masked during entry and passed to the backend through this terminal's process environment; it remains a secret in process memory. Do not use `setx`, dump environment variables, enable SDK debug logging, or share terminal captures. Stopping this backend returns to the finally block and cleans up the key. Use a password manager/organization-approved secret mechanism if already available; no new service is required for the local demo.

In a separate frontend terminal, set VITE_API_BASE_URL=http://127.0.0.1:8004 and run
`npm run dev -- --port 5177 --strictPort --bypass-lock`. These example ports must
be free. Create/classify only synthetic records after the agreed request budget
is approved. The evaluation runner reads process env too, but does not load .env.

## 3. Inspect mode without sending Ticket data

Open `/openapi.json` and check `x-ai-mode: GEMINI`, or open Ticket Detail and read **Backend mode: Gemini** plus the external-provider notice. These reads do not classify or verify the key/model. Mode indicates the selected adapter, not successful authentication.

The adapter requires key AND model at classify time and accepts finite timeout >0 and <=120 seconds (minimum SDK timeout1ms). AI_MAX_ATTEMPTS defaults1; opt-in2 retries transient transport failures (including timeout) and HTTP429/500/502/503/504 with short bounded backoff. Timeout is per attempt and quota/wait may increase with2; auth/config/input/local validation errors are not retried. It never falls back to mock. Developer API backend and `https://generativelanguage.googleapis.com` are explicit; ambient SDK Vertex/enterprise/base-URL overrides cannot redirect this adapter. No Live API was called during Module Enhancement.

## 4. Optional manual live acceptance — only after approval

Create a synthetic Ticket, explicitly select Classify, and verify persisted category/priority/summary, `classification_source=GEMINI`, UTC classified_at, unchanged status and dashboard counts. This sends the title and description outside the app and may consume quota. Do not use real customer data.

Expected safe failures: 503 for missing configuration or unavailable provider/authorization/quota, 504 timeout, 502 upstream/invalid output; no overwrite of existing classification. Retry only after checking configuration; do not paste raw errors or credentials into chat. A 503 does not uniquely identify the root cause because provider details are intentionally hidden.

On a failed or abandoned trial, stop the backend, allow cleanup above, and restart with AI_MODE=mock. If a key is exposed, revoke/rotate it privately in the provider console. Never commit a key even if `.gitignore` would normally exclude the file.
