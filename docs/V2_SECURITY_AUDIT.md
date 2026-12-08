# V2.0 Final Local Security Audit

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
