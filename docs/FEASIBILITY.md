# Phase 0 — Feasibility

Date: 2026-12-06. Recommendation: **GO WITH CONDITIONS**.

## Evidence and environment

- Working directory: `D:\AI-Ticket-Management`. Initially only the Owner's plan existed; no AGENTS.md, source code, credentials, or Git repository. The supplied chat rules are preserved in root AGENTS.md.
- `python --version`: 3.13.9; `node --version`: 26.14.0; `npm --version`: 11.21.3; `git --version`: 2.54.0.windows.1.
- Initial `git status` / `git rev-parse HEAD`: not a repository. Initialized local `main`; no commits, remotes, push, or history changes.
- Existing global SQLAlchemy 2.0.43, Pydantic 2.12.4, pytest 8.4.2, httpx 0.28.1, PyYAML 6.0.3. FastAPI, uvicorn, google-genai and openapi-spec-validator missing. Global packages will not be modified.
- Workspace writes and `.venv` creation verified (`.venv/Scripts/python.exe --version`: 3.13.9). Registry sockets were denied in sandbox (WinError 10013); read-only metadata query succeeded with approved escalation. Dependency installation requires explicit Owner permission under the supplied AGENTS rules.
- Markdown/Mermaid, YAML, source and automated tests can all be authored locally. Browser smoke capability will be checked in Phase 5.

## Architecture decisions

1. Keep the prescribed stack and three backend tiers. No category CRUD, auth, jobs, cloud, or additional product modules.
2. Serve hand-authored canonical `docs/openapi.yaml` (3.0.3) at `/openapi.json`, used by `/docs`. Validate using openapi-spec-validator; tests compare routes, DTO schema semantics and actual responses. Do not relabel generated 3.1 JSON Schema. FastAPI supports overriding app.openapi: https://fastapi.tiangolo.com/how-to/extending-openapi/ .
3. google-genai adapter with structured response, configurable model (no assumed live default), finite timeout, retries disabled, no automatic tools. Validate output locally. SDK reference: https://googleapis.github.io/python-genai/ . No key or live request needed for offline acceptance.
4. AI_MODE defaults to mock. Gemini configuration errors return 503 without fallback. Runtime mode is exposed as an OpenAPI extension `x-ai-mode`, read by the UI before enabling classification; results retain authoritative classification_source.
5. Classification reads a snapshot and releases the read transaction before invoking AI. An atomic conditional update checks updated_at after validation; concurrent changes return 409, concurrent deletion 404. This conservative guard also protects manual category/priority edits.
6. Standard errors: `{error: {code, message}}`; never return raw exception/provider text.
7. React uses browser History API for three routes and ordinary links; no router/UI dependency needed. Forms embedded in list/detail. Swagger UI assets use CDN (Swagger rendering may require internet); app mock demo does not.

## Task dependencies and estimates

| Phase | Depends on | Estimate | Output |
|---|---|---:|---|
| 0 feasibility | environment | 25 min | evidence, permission, dependencies |
| 1 requirements | 0 | 35 min | INVEST, GWT, traceability |
| 2 UX | 1 | 35 min | IA, screens, wireframes |
| 3 design | 1–2 | 65 min | C4, ERD, contract, UML, design gate |
| 4 backend/frontend/AI | 3, dependency permission | 230 min | working local MVP, tests alongside code |
| 5 validation | 4 | 55 min | API/unit/contract/build/UI evidence |
| 6 review/delivery | 5 | 35 min | fixes, README, review packet, handoff |
| Total | | 480 min | target, not a completion guarantee |

## Risks, mitigation and blockers

- Dependency approval/network availability: prepare exact manifests and design first; install only into `.venv` and frontend/node_modules after approval. BLOCKED for execution until approved.
- New Node runtime: use registry engine-compatible Vite, verify build; do not change system runtimes.
- API drift: canonical spec plus route/schema/status/response tests.
- AI output is untrusted: strict enums/lengths/keys, escaped UI text, no tools/SQL, atomic persistence only after validation.
- Live Gemini compatibility/model availability is NOT VERIFIED and optional; fake SDK tests required. Do not send Ticket content externally without separate permission.
- SQLite is single-machine demo storage, not a production concurrency guarantee; stale guard and foreign keys are tested.
- Reduce visual polish first if needed; never silently drop required artifacts or tests. Missing browser evidence yields PARTIAL, not offline PASS.

Offline scope is feasible subject to local dependency approval and successful execution checks. No architecture/scope change requested.

## Dependency selection

Exact direct versions are in backend/requirements.txt and frontend/package.json. Registry metadata verified FastAPI 0.165.2 and uvicorn 0.55.0 require Python >=3.11; google-genai 3.7.0 >=3.11; openapi-spec-validator 0.9.0 >=3.10,<4. Vite 8.4.1 accepts Node >=22.12; TypeScript 7.0.2 accepts >=16.20. React/react-dom 19.3.1 and matching type packages selected. Existing SQLAlchemy/pytest/httpx/PyYAML versions retained in isolated venv. Resolver required Pydantic >=2.12.5 for the SDK; updated pin from 2.12.4 to 2.12.5. SDK uses httpx2 (2.18.0), explicitly pinned because adapter catches its transport timeout. Installation, 39 tests, build and real Chrome UI smoke succeeded. Resolved npm lock and pip freeze saved. No system runtime upgrade.

Owner explicitly approved local dependency installation and all subsequent Phases. No remaining installation blocker. Browser tool initialization failed; real Chrome headless fallback verified UI. Phase6 suite:41 PASS including actual SDK offline transport. Later final hardening:44 PASS; pytest patched9.0.3 after advisory audit. Live Gemini remains NOT VERIFIED and separately gated. Current acceptance/security evidence is in FINAL_REVIEW_REPORT.md, TEST_REPORT.md and HANDOFF.md.
