# Portfolio hardening v1.0.0

Date: 2026-12-06 (Asia/Bangkok). Decision: **GO WITH CONDITIONS**.
Baseline local/remote main: `3785a23d89017122ba52dcf525c1989dff0f6f07`.
Working branch: `fix/v1.0.0-portfolio-hardening`, created from a clean tree.

## Assessment and design

| Item | Impact | Effort | Risk | Decision |
|---|---|---|---|---|
| Numeric signed-64 IDs lose precision in JS | High | Medium | Medium | Preserve numeric wire contract; decimal strings inside frontend, native JSON source reviver; fail closed on older browsers for unsafe integers |
| SQLite reuses highest deleted ID | High | Medium | High for existing data | Confirmed in isolated DB; schema decision requires Owner approval; no automatic migration |
| CI, lint, measured coverage | High | Low | Low | Prepare local workflow, no execution on GitHub before Git approval |
| Synthetic bilingual AI evaluation | High | Medium | Low | Measure current Mock honestly; opt-in Gemini runner, no Live calls |
| Reproducible demo data and clean clone | High | Low | Low | New-file-only seed, preserve Owner DB |
| MIT, security, design/docs alignment | High | Low | Low | MIT approved; defer noreply configuration to Git Approval Gate |

No new modules, stack, endpoints or layers. Keep 69 regression cases. Order:
Assessment → Design → Implementation → Testing → Independent Review → Fix (maximum two rounds).

## Verified ID findings and proposed schema decision

Isolated FastAPI/SQLite reproduction: create A (id=1), DELETE A, create B
(id=1). A stale URL can now refer to a different Ticket. Separately, a synthetic
row id=9007199254740993 returns HTTP 200 and exact numeric JSON from Python.
The existing frontend uses Number(path) and Response.json(), which round this ID.

Frontend fix does not change HTTP JSON or database schema: identifiers become
decimal strings only within React. Use JSON.parse reviver context.source when
available to recover exact decimal tokens. In browsers without that feature,
safe integer IDs still work; unsafe IDs show a safe error rather than targeting
another record. URLs are validated against positive signed-64 bounds with BigInt.

**Schema proposal approved by Owner (new DBs only):** add SQLite AUTOINCREMENT to Ticket
tables created in new databases. Existing databases need a separately reviewed,
offline backup/rebuild/copy/foreign_key_check migration. create_all does not alter
existing tables. No such migration will run against Owner data in this task.
Category IDs do not need this change (fixed seed, no delete API).
Do not silently narrow API bounds or claim that frontend changes fix ID reuse.

## Gates

- Owner approved MIT and local installation of coverage/Ruff dev tooling.
- Owner approved AUTOINCREMENT for new DBs; no existing DB writes/migration.
- No commit/push/merge/tag/release, Live API, quota usage or server termination.
- CI GitHub run, Live evaluation, Live end-to-end and commit identity remain gated.
- Deliver actual PASS / FAIL / BLOCKED / NOT VERIFIED evidence, then stop at
  **Final Owner Approval Gate**.
