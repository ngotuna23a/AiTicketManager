# v1.0 Final Release Packet

Date: **2026-12-08 (Asia/Bangkok)**. State: **OWNER-APPROVED RELEASE EXECUTION**.
This is the pre-commit execution snapshot. The completed publication record is
the [v1.0.0 GitHub Release](https://github.com/ngotuna23a/AiTicketManager/releases/tag/v1.0.0),
created only after hosted/clean-source checks PASS. Final local handoff records
the actual merge/tag/release SHAs/results. Next gate: **V2.0 Implementation
Approval Gate**; this release approval does not authorize v2 implementation.

## Release decision and verified baseline

Owner accepts release as **Offline MVP PASS** and accepts **Gemini Live E2E FAIL
(HTTP504)**. Keep the reviewed implementation and Gemini adapter unchanged. No
further v1 Gemini investigation, retry or quota use is planned. This decision
does not turn the failed Live check into PASS.

| Item | Verified value / status |
|---|---|
| Local branch | `fix/v1.0.0-portfolio-hardening` |
| Local HEAD and remote feature HEAD | `735e3cf59a9c93a77e0f94984d969ed7a4bab204` |
| Remote main | `3785a23d89017122ba52dcf525c1989dff0f6f07` |
| Remote `v1.0.0` tag | Absent when checked |
| Index | Empty; nothing staged |
| Application source / datasets | Unchanged from reviewed HEAD |
| Actual `backend/.env` | Ignored by `.gitignore:1`; not Git-tracked |
| Owner template change | `backend/.env.example` modified; contents NOT inspected; excluded |
| Release / merge / tag | Owner approved conditional on all release checks; pending at this snapshot |

Initial comparison used read-only `ls-remote`. Owner now approves feature docs
commit/push, hosted checks, conflict-free main merge, annotated tag and GitHub
Release. Repeat exact-SHA checks at each transition; no force push/history rewrite.

## Acceptance evidence

| Check | Status | Evidence / qualification |
|---|---|---|
| Offline MVP external review | PASS | Owner-confirmed review at exact HEAD |
| Hosted offline CI at exact HEAD | PASS | [Run 47873613639](https://github.com/ngotuna23a/AiTicketManager/actions/runs/47873613639) |
| Backend / frontend regression | PASS (recorded) | 119 backend + 5 frontend tests at reviewed HEAD |
| Coverage | PASS (recorded) | Statements 528/547 (96.53%); branches 69/76 (90.79%); combined 597/623 (95.83%) |
| Lint, TypeScript, build, UI smoke | PASS (recorded) | [Final AI evidence](FINAL_AI_QUALITY_EVIDENCE.json); 32 local UI groups |
| Gemini Live E2E | FAIL | Exactly one UI/app/HTTP attempt; provider and application HTTP504 |
| Gemini auth / output / persistence / edit | NOT VERIFIED | Downstream checks skipped after failure; no successful result |
| Current release preflight | PASS | Fresh local119 backend tests (13.67s),5 frontend, Ruff,TypeScript/build; combined coverage95.83% |
| Current release UI smoke | PASS |16 Chrome groups:10 CRUD/dashboard/errors/mobile/Swagger +6 bilingual classification/reload;0 Live calls; all test listeners stopped |
| Candidate docs static checks | PASS within scope |17 explicit paths: relative links, sensitive-path exclusion and known secret patterns; no private env/template reads |
| Fresh release-tag clean clone / hosted CI | NOT VERIFIED | No release commit/tag exists yet |

See [Live report](GEMINI_E2E_REPORT.md), [sanitized evidence](GEMINI_E2E_EVIDENCE.json)
and [test report](TEST_REPORT.md). Timeout cause beyond HTTP504 is unknown. The
one-request authorization is spent, with zero requests remaining.

Mock is a deterministic classifier, not an LLM. Frozen baseline accuracy is
24/24 Category, Priority and Joint; final holdout is 16/24 (66.67%) Category,
14/24 (58.33%) Priority and 10/24 (41.67%) Joint. Fourteen holdout cases have at
least one wrong label, including three HIGH-to-MEDIUM misses. Owner accepted
these limitations; no general 100% accuracy claim is allowed.

Old SQLite databases can reuse deleted highest IDs until an explicitly approved
offline migration. New databases use AUTOINCREMENT. No Owner database was opened
or migrated in this preparation. v1 has no authentication: use as a local demo;
do not present it as a public multi-user service.

## Reviewed documentation delta and candidate whitelist

Before this task, the E2E delta consisted of README, TEST_REPORT, PROGRESS,
HANDOFF and two new Gemini E2E documents. Their reported outcome is consistent:
Offline PASS, Live FAIL, remaining Live acceptance NOT VERIFIED. Historical
gate language in those records describes the earlier test, not current authority.

**Owner-approved v1 documentation commit whitelist: exactly these 7 paths.**
No application or v2 design file may be added to this release delta.

```text
README.md
docs/GEMINI_E2E_EVIDENCE.json
docs/GEMINI_E2E_REPORT.md
docs/HANDOFF.md
docs/PROGRESS.md
docs/TEST_REPORT.md
docs/V1_FINAL_RELEASE_PACKET.md
```

PROGRESS/HANDOFF also record that v2 research exists; this is documentation, not
v2 implementation. Keep the v2 blueprint in a **separate documentation change**:
`docs/V2_FEASIBILITY_REPORT.md`, `docs/V2_IMPLEMENTATION_PLAN.md`, and the eight
explicit files under `docs/v2/` listed by that plan. Do not use a directory-wide
`git add` or include v2 code in the v1 release.

Excluded: Owner-modified `backend/.env.example`, all actual `.env`/credential
files, databases/journals/backups, spent Live harnesses, artifacts, caches,
node_modules, .venv and build output. The modified template is **NOT VERIFIED**;
do not inspect its values or presume it is safe to publish. A later Owner-approved
sanitized template review is needed if its change is to be included anywhere.
Until resolved separately, whole working tree cleanliness cannot be claimed.

## Final release checklist

- [x] Baseline/local/remote feature match; main unchanged; no v1.0.0 remote tag.
- [x] Actual env is ignored and untracked without reading its contents.
- [x] Reviewed implementation, frozen evaluation data and architecture preserved.
- [x] Owner accepts Offline MVP boundary, Mock limitations and Live HTTP504.
- [x] Release candidate documentation and design-only files checked separately.
- [x] Owner approves exact whitelist and conditional commit/push/merge/tag/release;
  unrelated template excluded and preserved, never reset/stashed silently.
- [ ] Re-scan only explicit candidate files for secret patterns/credential paths;
  review complete staged diff and file count, without reading private env files.
- [ ] Use previously confirmed GitHub noreply identity for author and committer.
- [ ] Commit/push feature branch; verify local SHA equals remote SHA and offline
  hosted CI passes at that exact new SHA. No Live keys/secrets in CI.
- [ ] Review PR against main, including all earlier feature-branch work, not just
  this seven-file delta. Confirm no real database or sensitive release assets.
- [x] Owner approves merge after all checks; use merge commit with expected head
  lease, stop on conflict/CI failure/unexpected scope; never force push.
- [ ] Test merged SHA in clean clone with Mock, no private env and a new demo DB;
  run documented tests/lint/build, safe seed and UI smoke. Record actual results.
- [x] Owner approves annotated `v1.0.0` tag and Release after checks PASS at exact SHA.
- [ ] Verify tag points to approved merged SHA; publish accurate release notes.

## Approved Git / release sequence — checks before every mutation

1. Recheck remote heads/index, seven-path whitelist, staged diff and safe scan.
   V2 plans are updated locally but excluded from this v1 documentation commit.
2. Commit and non-force push to the existing feature branch, then inspect offline
   CI. Keep the unrelated template change local; report tree status honestly.
3. PR to main with exact source SHA and release scope. Use a merge commit
   preserving reviewed feature history, within Owner's conditional approval.
4. After all pre-merge checks PASS, merge; record the resulting main SHA. Run fresh offline
   release checks before proposing the tag. No migration or provider calls.
5. After merged-SHA checks PASS, create annotated `v1.0.0`, push only that tag and
   create GitHub Release. Never create a tag before final SHA/CI approval.

Suggested title: **AI Ticket Management v1.0.0 — Offline MVP**. Notes: three
modules; deterministic bilingual Mock; manual review; local SQLite persistence;
119+5 recorded tests and measured coverage; Gemini adapter retained but current
Live E2E failed HTTP504; no production auth and accepted Mock/legacy DB limits.
Use only synthetic screenshots/evidence and source archives. MIT LICENSE already
exists; do not recreate or change it. v2 is a separately approved future design.

UI evidence is in ignored artifacts/v1-release-20261208-owner1/. The first harness
cleanup used an immediate socket check and observed a teardown race after all16
UI checks passed; subsequent inspection found no listeners. The test-only harness
now waits boundedly for teardown; its fresh second run fully PASS. No application
fix or Owner-server termination was needed. Cold-source verification after merge
must also pass; do not count the original cleanup probe as a complete run.

No application change, dependency installation, Owner DB operation or Live request
is authorized. Approved Git publication is the only new external write in this
step. V2 remains a local design; stop at V2.0 Implementation Approval Gate.
