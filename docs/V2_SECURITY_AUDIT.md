# V2.2 hosted Git delivery verification

Source `89e71bd1ef5f5b8b47a43c1b1f5f0952951738a8` passed [offline hosted CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48059444825):366 backend tests66.53s,
44 frontend tests,94.68% combined coverage; Ruff, secret scan, TypeScript and
build PASS. All account authorization/last-admin concurrency/revocation/
reactivation/assignment and existing migration regressions run in that suite.
No source, schema, dependency or provider-policy change in publication. Source
hashes and exact29-file diff verified; private Owner template excluded/unread,
.env untracked/ignored, no sensitive artifact committed. Live requests0.

Final documentation HEAD receives separate offline CI verification in the Owner
handoff. Browser UI, fresh advisory audit, Live and production NOT VERIFIED.
Historical local and earlier release results below remain labeled snapshots.
Gate: **V2.2 EXTERNAL REVIEW GATE**; no merge/tag/release/deploy.

---
## Historical verification checkpoints

# V2.2 offline security review - 2026-12-08

PASS within tested local scope; no open P0/P1/P2 after two independent rounds.
ADMIN-only account endpoints, strict DTOs/canonical IDs, Argon2id STAFF creation,
no default/password/hash/token response or user delete. BEGIN IMMEDIATE covers
current ADMIN recheck, expected_version, final-active-ADMIN count, CAS update
and all-target-session revocation as one transaction. Concurrency, rollback,
old access/refresh denial and no resurrection on reactivation are tested.
Public registration remains CUSTOMER-only. Account changes preserve ownership,
assignment/message history/ledger; non-STAFF/inactive actors lose processing
rights and ADMIN can reassign. Self update clears browser identity; historical
cross-tab protections retained. No changes to budget/provider admission.

366 backend/44 frontend PASS;94.68% combined coverage. New repository zero-row
CAS fallback and prior password verifier/JWT/CSRF/auth/budget defensive branches
are not all covered; exact gaps in V2_2_TEST_EVIDENCE.json. This is not100%
security-path coverage or a formal penetration test. No dependency changes;
pip check PASS, fresh vulnerability-advisory scan NOT VERIFIED (old advisory
reports below remain historical). Known-pattern secret/path scan PASS over Git-
visible public files; Owner template excluded/unread, .env ignored/untracked.
Ignored runtime data is not scanned/read; no claim of exhaustive secret absence.

No Owner DB, private env/template contents, provider endpoint/key, Live grant or
new dependency operation. Browser UI and production readiness NOT VERIFIED.
SQLite single-node/search scaling and absence of MFA/recovery remain accepted
MVP limitations. No commit/push/release. Gate: V2.2 FINAL REVIEW GATE.

---
## Historical verification

# v2.0.0 Offline MVP release security checkpoint - 2026-12-08

Frozen source/lockfiles retained;265 backend/29 frontend, Ruff/typecheck/build,
pip compatibility and93.69% coverage PASS. Final whitelist/staged known-pattern
secret/path scan is required before commit; public status recorded in release
evidence. No real .env/key/Owner DB read or change; private .env.example changes
remain excluded/unread. No raw Console image, Workspace ID, database or private
artifact is distributed. Existing dependency advisory results below are historical;
this release does not claim a fresh advisory scan or production security certification.

Owner accepted Offline MVP, revoked Live permission and stopped further sandbox
investigation. Claude Live NOT VERIFIED, physical requests0; no inferred key or
adapter defect. Budget reservations remain conditional per-DB application controls,
not a provider invoice cap. Mock is deterministic rules, not an LLM. Prior UI
smoke/screenshots are historical, not rerun. [Release evidence](V2_RELEASE_EVIDENCE.json)
records gaps/residual risks. Gate: V2.0 RELEASE COMPLETED - OWNER REVIEW GATE.

---
## Historical security checkpoints

# Claude E2E preflight containment - 2026-12-08

Approved exact SHA15f40270bd96c55b096baf589bdbec647fd16ff8/source unchanged.
Supported UI kernels failed before UI access; stopped before Live runtime,
private key loading or grant creation. Provider sends0, Admin/model/token/warmup
probes0. No Owner env/config/DB/server change, dependency or Git publication.
67 focused guard/config/send tests PASS12.18s, using synthetic variables/fixtures
only. Workspace Global remains PASS via current Owner Console attestation, not
Admin API; no raw image/Workspace ID or credential is added to evidence.
Live auth/output/usage/geography/settlement remain NOT VERIFIED. Secret-pattern
scan of changed delivery docs is recorded at final seal; no full history/new
vulnerability advisory audit is claimed. No invoice cap assertion. Historical
security findings remain intact. Recommend Offline MVP; no automatic retry or
remediation cycle. Gate: V2.0 FINAL RELEASE APPROVAL GATE.

---
## Historical security checkpoints

# Final budget Git delivery security checkpoint - 2026-12-08

Workspace Global **PASS according to Owner Console evidence**, not Admin API:
storage geo United States, inference Global by default/any geo allowed. No raw
image, Workspace ID, provider key or personal information is committed. No key
is read or loaded; no .env, Owner DB, account setting or dependency is changed.
The previous workspace NOT VERIFIED statements below are historical snapshots.

Only the approved Budget Guard constants/tests/docs are published. Exact14-file
whitelist, raw/staged hashes, staged diff, path/secret scan and current approved
GitHub noreply identity must pass before commit; Owner template remains excluded.
Source-delivery commit `69b7f4499ae414ba509b97a1146d5c1ea3dc3ec9` passed [hosted offline CI](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48032081260):265 backend,29 frontend,93.69% combined coverage, Ruff, TypeScript, build and secret scan. This documentation handoff changes no source/tests/dependencies. Final documentation HEAD is rechecked after publication; exact final SHA/run are supplied in the Owner handoff.
Actual Live requests0, no Live grant. Offline guard remains PASS; conditional
reservation is not an invoice cap. CI uses Mock/fake transports and no provider secrets.
No separate network-egress capture or new vulnerability-advisory scan is claimed.
Stop at FINAL BUDGET EXTERNAL REVIEW GATE. Prior security findings/limits remain.

---
# V2.0 Final Local Security Audit

## Budget-bound adjustment checkpoint —2026-12-08

Only production change since reviewed1c3ec127: whole-context input policy1M and
ledger version. Account caps, atomic admission, dispatch/idempotency and unknown-
usage handling are unchanged. Legacy50,000 grants deny before provider access;
502,560 is the calculated minimum. The future550,000 one-request proposal needs
separate Owner approval and an explicit reservation, with no cache/tools/geo
modifiers and verified global workspace default. Omission alone does not prove
global; workspace geography is NOT VERIFIED, and unknown/US must stop preflight
before a Live grant/key load. Over-bound usage still records debt and disables admission. See
[assumptions and residual billing risks](CLAUDE_BUDGET_BOUND_RESOLUTION.md).
No real credentials/config/Owner DB were read or changed; Live requests0.
Local full suite265/29, lint, typecheck/build and pip check PASS. Pattern-scan
scope/results and targeted Independent Review are recorded in the linked
[evidence](CLAUDE_BUDGET_BOUND_EVIDENCE.json); this is not a fresh dependency
advisory-database audit or provider invoice verification.

## External R3/R4 remediation — current checkpoint2026-12-08

External baseline22cf8fa8a7030201084bfc3959e6a1775ebb2473: CONDITIONAL PASS.
Both findings reproduced before fixes with synthetic values/fake transports.
R3 now pins active and reloaded per-tab canonical user ID, rejects cross-cookie
identity changes, blocks implicit restoration after clear, and fences delayed
login/logout/refresh. Cross-tab auth notifications invalidate peers. SessionStorage
holds only nonsecret canonical ID/sign-in marker, never JWT/email/password.
Same-ID reload and a genuinely new tab without a prior identity remain valid.

R4 explicit lazy resolver supports ANTHROPIC_API_KEY and legacy CLAUDE_API_KEY;
distinct nonempty values return generic503, equal aliases accepted. Unsupported
provider rejects before key lookup; actual paid model/budget gates unchanged.
SDK receives the resolved key explicitly, not auto-discovered credentials.
Tuning env names are not overrides; documented in the remediation report/Live plan.
New tests exercise second physical send, wrong method/host, invalid keys,
cache usage and unresolved reservation retention, all with fake transports.

Fresh backend258 PASS, preserving228; frontend29 PASS, preserving14; combined
backend coverage93.60%.39 fresh UI groups PASS (23 v2 +16 legacy). Exact
remaining coverage gaps are recorded in
[remediation evidence](V2_EXTERNAL_REMEDIATION_EVIDENCE.json).
Round1 review found a reload listener-gap variant of R3; per-tab ID pin/fresh-
instance regressions added. Round2 final PASS; no third round. No new dependency,
real env/key access, Owner DB operation, Live or Git delivery. Hosted CI for
the uncommitted remediation is NOT VERIFIED; prior228/14 PASS remains historical.

---
## Archived pre-remediation audit (historical measurements)

Date:2026-12-08 (Asia/Bangkok). Scope: approved local v2.0 subset, baseline
8d938195124659a2d8973aa86c96fce7abdf4925. **PASS within the offline verification
scope**, subject to the residuals below. Not a penetration-test certification.

| Boundary | Implementation / verified evidence | Status |
|---|---|---|
| Passwords |Argon2id m19456/t2/p1;15–128 chars; hash only in DB; no public hash DTO/default credentials; hidden bootstrap prompts |PASS |
| Access/session |HS256 only; separate >=32-byte signing secret, typed issuer/audience/time/UUID claims, <=900s; active session/current DB role required; tamper/expiry/revoke tests |PASS |
| Refresh/logout |Opaque random token stored as digest; rotation/replay family revoke; HttpOnly refresh, Secure default, session-bound CSRF+exact Origin; logout revoke/clear |PASS |
| Privilege escalation |Public registration rejects role/extra fields; no account-management routes; privileged bootstrap is new-file-only; CUSTOMER cannot self-promote |PASS |
| BOLA/IDOR |Owner-scoped queries/counts/detail; foreign404; CUSTOMER mutation403; STAFF/ADMIN policy and changes-in-flight tests; v1 routers absent in v2 |PASS |
| Input/output |Strict DTOs/enums/lengths,16KiB body limit before copy/parse, JSON415, canonical signed64 strings, literal LIKE, SQLAlchemy bound queries, CAS, schema-checked AI |PASS |
| Browser |Memory access token only; no token URL/storage; no mutation retry; account epoch fences; exact CORS; React text rendering; security/no-store headers |PASS |
| AI privacy |Only synthetic tests; real provider key resolved lazily after runtime/grant/reservation gates, never startup/Mock; fixed endpoint, no tools, no paid fallback |PASS offline |
| Request/budget |Retries0, redirect denial, one-send hook; atomic persisted bounds/request reservations/idempotency, uncertain hold/debt shutdown, no web grant endpoint |PASS fake transport/SQLite |
| Errors |Generic auth/provider messages; no raw provider body/credential echoes; password DTO SecretStr; validation/error tests |PASS |
| Dependencies |Pinned v2 lock; original pins retained; OSV69 packages0 advisories, npm audit0 vulnerabilities, pip check PASS |PASS at audit time |
| Secrets/artifacts |Known-pattern scan current files and152 historical blobs; actual private env ignored/untracked, deliberately unread; DB/build/profile artifacts ignored; Owner template excluded |PASS with stated scan limits |
| Architecture/data |Separate secured factory/metadata; existing unknown/v1 DB rejected; no automatic Owner migration/import; isolated synthetic databases and owned-process cleanup |PASS |

## Independent findings and fixes

V2-R1 (P2): delayed401/200 from account A could clear or retry under account B.
Request epochs now fence dispatch/refresh/retry/clear/return. Three POST401/
GET401/GET200 regressions PASS; reviewer Round2 verified the fix.

V2-R2 (P2): rejected IP attempts still allocated unique account throttle rows.
IP admission now stops before allocating account rows.120 unique emails from
one IP yield20 normal failures/100 throttled with21 rows, not121. Regression
PASS; reviewer Round2 verified. No unresolved blocking security finding in the
reviewed offline scope. See [independent review](V2_INDEPENDENT_REVIEW.md).

## Credentials and dependency audit limits

No actual `.env`/credential file read, loaded or rewritten. Existing Owner key
was not requested again. The Owner-modified `backend/.env.example` was not read;
only size/mtime were compared with initial metadata, unchanged. It is explicitly
excluded from future candidate files. New `backend/v2.env.example` has placeholders
only; browser build uses no env files and exposes only public app-version/base
URL configuration prefixes. Synthetic forbidden VITE key marker was absent in JS.

Current-tree/history scans identify known secret formats and credential/database
paths, not every encoded or unknown secret. No sensitive test DB, cookies,
browser profiles, dependency directories or raw HTTP captures are deliverables.
Screenshots contain synthetic data only. OSV/npm results are point-in-time known
advisories, not an absolute security guarantee; re-audit before future delivery.

## Residual risks / NOT VERIFIED

- Claude Live/model acceptance/authentication/accuracy/actual usage billing remain
  NOT VERIFIED. All SDK calls in tests use fake transports. A static rate card
  and app ledger cannot guarantee a vendor invoice cap. Verify pricing/billable
  units/input bounds and obtain an explicit bounded grant before future Live.
- V2 Gemini Live admission fails closed; retained legacy adapter is not evidence
  of verified v2 billing. Historical v1 Gemini HTTP504 was accepted, not retried.
- Concurrent cross-tab refresh can revoke the family and require re-login;
  this fails closed. Expired refresh/session digest retention needs maintenance.
- Loopback HTTP can explicitly disable Secure cookies for local demo only.
  Production TLS/reverse-proxy/Origin configuration and operational rate controls
  are NOT VERIFIED. No MFA/email verification/recovery/public-deployment approval.
- SQLite single-node throughput, malicious distributed registration, infrastructure
  denial-of-service and formal penetration/WCAG testing are not certified here.
- Coverage is not complete:80 missing statements/61 branch arcs. Exact per-file
  gaps are retained in [test evidence](V2_TEST_EVIDENCE.json); no security100% claim.
- No real Owner DB import/migration, hosted v2 CI, Git publication or release
  performed. Local review PASS does not authorize those actions.

Gate: **V2.0 Final Implementation Review Gate**.
