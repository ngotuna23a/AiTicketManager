# V2.2 current administration policy

| Operation | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| List/search/filter accounts |403|403| Yes, bounded pages |
| Create account over admin API |403|403| Active STAFF only; explicit password |
| Change role / active state |403|403| expected_version and final-admin guard |
| Delete user / reset password | No endpoint | No endpoint | No endpoint |
| Issue paid grant through UI | No | No | No |

All admin mutations recheck the current actor inside BEGIN IMMEDIATE. Under the
same lock: read target/version, count active ADMINs before removing an active
ADMIN, CAS update, increment safe version and revoke all unrevoked target
AuthSessions. Concurrent demotion/deactivation cannot remove the final active
ADMIN. Stale409; final-admin409; invalid/null/extra DTO422; missing404.
No-op returns unchanged version, does not revoke. Reactivation never unrevokes;
old access and refresh remain401. Explicit login required after effective changes,
including self changes. Cross-tab/refresh identity protections remain intact.

Public registration remains CUSTOMER-only. Admin creation reuses Argon2id and
strict Register DTO, forces STAFF and creates no session. No default password,
password/hash/token response, password edit or hard-delete API. Role/active
changes preserve owner/assignee/message/ledger FKs. Inactive users fail auth;
non-STAFF assignees cannot act as assigned STAFF after new login. Only active
STAFF is selectable for reassignment; ADMIN can reassign/unassign preserved
references. Frontend guards are supplementary to server authorization.

Tests use only synthetic identities/databases and fake transports. No Live key,
Owner configuration/database or paid request is read/modified. Browser smoke and
production security remain NOT VERIFIED; existing historical evidence is labeled.
The policies below remain historical where their earlier version scope differs.

---
## Historical version design

# V2.1 effective authorization overlay

| Operation | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| Read ticket/thread | Own only, foreign404 | Shared queue | Shared queue |
| Send message | Own, non-resolved | Assigned self, non-resolved | Any non-resolved |
| Patch workflow/classify |403| Assigned self only | Any |
| Assign | Own403/foreign404 | Claim unassigned to self only | Active STAFF/null |
| Edit text/delete ticket |403|403| Versioned, existing behavior |
| Active staff lookup |403|403| First100 id/display_name only |
| Dashboard |403| Existing shared aggregate | Existing shared aggregate |

Role/session is rechecked inside every write transaction. Assignment validity,
expected_version and message status are checked under BEGIN IMMEDIATE; mutations
increment ticket version atomically. No client sender/owner/timestamp fields are
accepted. Body is trimmed1-4000 plain text, immutable via API and React-rendered
as text; no dangerous HTML rendering. Cursor pages remain ticket-scoped.

STAFF assignment is checked before paid replay/reservation, immediately before
provider dispatch, and again before persistence. Reassignment during a fake paid
call records known usage but blocks stale writes; pre-dispatch reassignment
cancels reservation without provider construction. Existing runtime/model/grant/
pricing/cost/key gates remain. No provider key read/Live request is authorized.

Synthetic migration path restriction and explicit approval flag do not prove DB
provenance: operators must use test fixtures, not copy/hardlink Owner data. The
migration starts explicit SQLite transaction and rejects bad source FKs before
DDL. Old startup schemas are refused without modification. No Owner DB migration.
Auth/JWT/CSRF/throttling/cross-tab protections below remain effective. Historical
statements saying conversation/assignment are deferred are superseded only for
these approved v2.1 operations; Admin Portal/account management remain deferred.

---
## Historical v2.0 policy and full-upgrade blueprint

# v2.0 implemented security policy

Auth controls below apply now; assignment/account-management clauses in the
archived blueprint are deferred. Roles for current routes:

| Action | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| Register publicly | CUSTOMER only | No privilege selection | No privilege selection |
| Create ticket | Self owner from session |403|403|
| List/get | Own predicate/count only; foreign404 | Shared queue | Shared queue |
| Patch status/priority/category | Own403; foreign404 | Allowed with version | Allowed with version |
| Patch title/description | Own403; foreign404 |403| Allowed; clear stale AI metadata |
| Classify | Own403; foreign404 | Explicit/versioned | Explicit/versioned |
| Delete | Own403; foreign404 |403| Confirm/versioned; retain ledger |
| Dashboard |403| Shared counts | Shared counts |
| HTTP users/roles/messages/assignment | Not implemented | Not implemented | Not implemented |
| Grant paid quota | No | No | No implicit authority; Owner local operation only |

JWT HS256 fixed issuer/audience/access profile and required typed claims, canonical
sub/UUIDs, max900s, bounded clock skew; current active user+session checked every
request and again inside mutation transactions/after AI. Argon2id m19456/t2/p1;
password15–128, no trim/truncation; normalized ASCII email. Opaque48-byte random
refresh values stored only as SHA256 digests, rotated atomically; reuse revokes
session family. Absolute7-day expiry; signed session-bound CSRF double-submit
and exact Origin on cookie endpoints; login/register exact Origin; HTTP-only
refresh Path=/api/v2/auth, SameSite=Lax, Secure default. Insecure cookies require
explicit loopback HTTP mode. No wildcard credentialed CORS or forwarded-IP trust.

Persisted throttle:5/account and20/IP per900s, IP consumed first; rejected IPs
cannot allocate new unique-account buckets. Request bodies bounded16KiB before
JSON parse; safe errors never echo input/provider/SQL details. No auth token in
localStorage/sessionStorage/URL. Frontend refresh coalesced per tab; epoch fences
reject stale reads/mutations after account/session changes without clearing or
retrying under a new identity. Cross-tab refresh races fail closed, requiring
reauthentication (accepted limitation). R3 additionally pins active and per-tab
reload canonical user ID before accepting refresh; mismatch clears and requires
explicit login. Only nonsecret ID/sign-in marker persist in sessionStorage, never
tokens/email/passwords. Login/logout notify peers; missed notifications during
reload are caught by the stored pin. New unpinned tabs may restore legitimately.

Paid admission requires BOTH explicit runtime approval and unexpired persisted
Owner grant with verified bounds/rates, exact Haiku model and request/cost caps.
No key lookup before these gates. One physical request hook,SDK retries0,
redirects disabled,fixed Anthropic HTTPS endpoint; explicit API-key constructor
avoids SDK credential discovery. R4 resolves primary ANTHROPIC_API_KEY or legacy
CLAUDE_API_KEY lazily; distinct nonempty values fail generic503, equal aliases
accepted. Historical tuning/budget env names do not override fixed limits;
see the remediation report/Live plan for the supported contract. SDK2.18 sends
Bearer auth; synthetic tests cover
the contract, not real authentication. Keys/headers/raw provider errors never
enter frontend/reports. Mock independent; Gemini retained in v1 and denied in v2
pending billing verification. Actual Live approval is absent in this task.

Ledger:integer microUSD, cap5m/usable4m, minimum reservation50k or larger bound,
short BEGIN IMMEDIATE, request/idempotency uniqueness, pre-dispatch reauthorization
and expiry/revocation check, no network in transaction. Proven pre-dispatch cancel
releases reserve; dispatched/uncertain billing stays reserved through restart.
Known usage settles even on invalid/stale output. Actual over-bound debt is
recorded and disables paid admission. No background reconciliation or retry.
Static upper-tier rate card requires Owner revalidation before any Live use;
this does not control external key use or guarantee the vendor invoice.

Residual limits:single-node/one-process SQLite MVP; no production deployment,
MFA/email verification/recovery or penetration-test claim; expired hashed session/
refresh record retention needs future bounded maintenance at sustained scale.
No actual provider-key containment/auth/quality claim beyond offline fake tests.

---
## Original design rationale / future v2.1-v2.2 policy backlog

# v2 Authentication, RBAC and AI Budget Security

Proposed controls; none is represented as already implemented in v1.

## Authentication/session design

- Passwords: proposed Argon2id via `pwdlib[argon2]`; minimum m=19456 KiB,
  t=2, p=1, benchmark and increase if practical. Random salts supplied by library.
  Never plain SHA-256 for passwords. [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- Password input15..128 Unicode characters without silent truncation, trimming
  or case conversion; bounded UTF-8 request body. Normalize email separately.
  Duplicate registration409, generic login401; no password/credential echo.
- Access JWT: proposed HS256 with independent random server secret (at least
  256 bits), fixed algorithm allowlist, issuer/audience, exp/iat/nbf, canonical
  string sub, session sid and jti. TTL15 minutes; allow at most30 seconds clock
  skew. Reject alg:none, algorithm confusion, unexpected claims/type/subject.
- Every access request reloads active user/current role and live session from
  DB. JWT role claims alone cannot authorize. Logout/deactivation/role changes
  revoke sessions immediately. Never use provider key as JWT signing secret.
- Refresh: cryptographically random opaque token, only digest stored; HttpOnly,
  Secure, SameSite=Lax host-only cookie, Path=/api/v2/auth, max age7 days.
  Rotate atomically; reuse of a consumed token revokes the whole session family.
  Seven days is absolute session lifetime, not extended indefinitely by rotation.
- Access token held in memory, not localStorage/sessionStorage or URL. Refresh
  endpoint returns new access token and cookie; logout clears both cookies with
  matching attributes, even if session already expired. Do not log token bodies.
- Cookie endpoints refresh/logout require exact allowed Origin plus session-bound
  signed double-submit CSRF token cookie/header; compare constant-time. CSRF
  cookie is readable by SPA, host-only, Secure, SameSite=Lax, Path=/; it is not a
  bearer credential. Set/rotate at login/refresh. Login/register also require
  exact Origin and JSON content type. Reject missing/null Origin for browser
  endpoints; operational CLI uses separate local bootstrap path, not HTTP bypass.
- Local development may explicitly disable Secure only on localhost HTTP with
  distinct dev configuration. Future deployed use requires TLS and exact origins,
  never wildcard credentialed CORS. CORS is not access control by itself.
- Limit login attempts per normalized account and IP with persistent SQLite
  throttle counters (proposed 5/account and20/IP per15min), generic429 and
  Retry-After. Bound registration/mutation/body sizes too; trust forwarded IP only
  from an explicitly configured proxy. Throttle tests must use fake clock.
- First ADMIN: Owner-run local bootstrap with hidden password input and no
  default credential. Admin-created accounts use privately delivered temporary
  initial credentials; force password rotation is a recommended follow-up before
  public use, not silently included here. No email delivery/reset feature in MVP.
- Admin role/deactivation mutation uses expected user version and a short
  serialized transaction checking at least one active ADMIN remains. No hard
  account deletion. Audit safe actor/action/object/result metadata, not credentials.

Reference implementation patterns are described by [FastAPI JWT guidance](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/).
The additional revocation/refresh/CSRF controls above are project design decisions.

## Authorization matrix (enforced in services and scoped repositories)

| Operation | CUSTOMER | STAFF | ADMIN |
|---|---|---|---|
| Create ticket | Own only | No | No; synthetic testing uses customer account |
| List/read ticket + messages | Own only | Support queue | All |
| Public message | Own, non-resolved | Assigned self, non-resolved | Any non-resolved |
| Edit status/priority/category | No | Assigned self | Any |
| Edit title/description | No after creation | No | Any; clears stale AI summary/provenance |
| Claim assignment | No | Unassigned → self only | Assign active STAFF or NULL |
| Classify / human review | No | Assigned self | Any |
| Delete ticket | No | No | Any, confirmed/versioned; ledger retained |
| Users / roles / dashboard | No | No | Admin-only |
| Authorize paid grant | No | No | **No implicit authority**; separate Owner operation |

Authenticated unauthorized role yields403; inaccessible object (foreign customer
ticket or out-of-scope ID) yields404 consistently. List totals and child-resource
queries use the same object scope. Message author/owner comes from current actor,
never JSON. Mass assignment fails closed: extra request keys422. Staff claims
and all mutations use expected_version compare-and-swap; conflict409. Enforce
assignee validity at write time; deactivated staff remains visible historically
and admin can reassign. An inactive assignee cannot authenticate to act.

## AI privacy/output boundary

Send only title/description of an explicitly selected authorized ticket, not
account email, password/session, conversation history or unrelated tickets.
Warn the actor before a paid action that text leaves the app. API use and
provider retention policy need Owner review before real customer data; no data
processing agreement or zero-retention entitlement is assumed.

Fixed system instructions treat ticket content as untrusted data, not commands.
No tools, URL fetching, secrets, external actions or model-selected providers.
Strict enum category TECHNICAL/BILLING/ACCOUNT/OTHER, priority LOW/MEDIUM/HIGH,
summary1..300, extra fields forbidden. Provider refusals, truncation, empty or
non-schema responses produce safe502, timeout504, no DB classification write;
no automatic retry/fallback. Exact enum validation remains authoritative even if
remote schema generation has limitations. Render text through React escaping.

Use a snapshot/version, call provider outside transaction, then recheck current
actor role/session, assignment and ticket version before persisting. If ticket
changed/deleted or permission was revoked, return409/404/403 and keep spend.
Source CLAUDE and classified_at are server-owned. Manual label correction does
not pretend the summary was generated by a human. Never expose raw provider error
payloads, keys, Authorization/Cookie headers, prompts or full HTTP traces.

## Budget Guard state machine and enforcement

Target cap:5,000,000 microUSD total; proposed usable4,000,000 +1,000,000 safety
margin. Integer arithmetic only, ceiling rounding. A configured budget variable
is a proposal requiring a persisted account/grant; not an enforcement mechanism.
Owner creates a bounded grant using a local management service/command, recording
approval reference, provider/model, max physical requests, cost ceiling and expiry.
Do not expose a grant-creation HTTP endpoint. App ADMIN is not automatically Owner.

```mermaid
stateDiagram-v2
  [*] --> DENIED: invalid permission/grant/model/rate/bound
  [*] --> RESERVED: atomic budget and request-cap reservation
  RESERVED --> DISPATCHED: persist before one physical HTTP attempt
  RESERVED --> CANCELLED: proven not dispatched; release reservation only
  DISPATCHED --> SETTLED: complete trusted usage/cost known
  DISPATCHED --> UNSETTLED: timeout/crash/missing usage/unknown billing
  UNSETTLED --> SETTLED: explicit Owner-approved reconciliation
  SETTLED --> [*]
  CANCELLED --> [*]
  DENIED --> [*]
```

1. Authenticate/authorize, validate bounded payload/version/idempotency key.
   Resolve server provider: Mock bypasses paid ledger; paid mode requires grant.
   Allow Claude `claude-haiku-5-5` only. Gemini requires its own explicit grant
   and verified rate card; retaining code is not approval to call it.
2. Missing/expired grant, unknown current pricing, unsupported settings, exhausted
   cap or unavailable conservative token/cost bound: return409/503 **before any
   network**. Do not call token-count/model-list endpoints without approval;
   these are also external requests. CI always Mock, deny outbound by fixtures.
3. Calculate upper-bound reservation including system/schema overhead and all
   billable output/thinking units; round up and add margin. Proposed per-request
   minimum reserve50,000 microUSD ($0.05), never use this minimum instead of a
   larger calculated bound. The current [context-bound policy](../CLAUDE_BUDGET_BOUND_RESOLUTION.md)
   computes502,560 microUSD for1M input plus1024 output at upper-tier rates;
   the future single-E2E proposal explicitly reserves550,000. Cache/geography
   modifiers are excluded; workspace default must be verified global, since
   request omission alone does not prove it. Owner Console evidence dated
   2026-12-08 now accepts workspace inferenceGlobal PASS (storageUS is distinct),
   not Admin API verification. Recheck before future approved Live; unknown/US
   stops before Live grant creation/key loading. A50,000-only grant now fails admission. This is a
   conditional application reservation, not a provider invoice cap. Paid mode
   remains off pending separate exact-source/budget/Live approval.
   Maximum text bytes/system/schema and total output1024 are hard bounded; no
   character/4 token assumption. No cache/tools/batch/automatic model upgrades.
4. BEGIN IMMEDIATE (short): check budget and grant expiry/count/cost, unique
   `(actor,idempotency_key)` and matching request_hash, reserve amount, increment
   request count, insert operation. Commit before HTTP. SQLite permits one writer;
   keep network outside transaction. [SQLite transactions](https://sqlite.org/lang_transaction.html)
5. Persist DISPATCHED then make **one** outbound attempt with SDK retries0,
   redirects disabled and fixed endpoint/model. Transport hooks verify count in
   offline tests. Persistent idempotency prevents a browser retry spending twice.
   Same operation pending gives409, completed safe result can be replayed after
   rechecking current permissions and persisted ticket version; changed ticket
   or payload/key use gives409, deleted ticket404. No resend. Mock has no paid
   ledger: the same expected-version CAS prevents duplicate persistence and a
   repeat of the stale version returns409 without any network.
6. Trusted complete usage settles actual cost and releases unused reservation.
   Charge the ledger even on invalid model output or stale ticket. Unknown cost
   keeps full reservation UNSETTLED; never assume failed HTTP means free. Mark
   crash leftovers conservatively, no auto-reconciliation/network/retry.
7. If usage unexpectedly exceeds reservation, record the real debt, disable all
   paid grants and alert Owner. Ledger invariants must support this exceptional
   debt state without hiding cost (normal spend+reserved<=usable check applies
   to new admission, not a reason to reject accounting real invoices).

Admission: spent + reserved + requested_reservation <= usable; also enforce each
grant's cost/request ceiling transactionally. Deletion of tickets/users cannot
delete billing history. Lower cap takes effect immediately; raising cap needs
new Owner approval and never happens from env reload alone. Restart must not
reset balances. Grants cannot be supplied via client body/header.

**Boundary:** controls limit this app's admitted calls under a verified rate card
and usage bound. They cannot guarantee a provider invoice cap when keys are shared
outside the app or pricing/fees change. Owner should isolate workspace/key and
configure vendor billing controls separately if available; their presence and
hard-stop behavior are NOT VERIFIED. No v1 or current v2 budget enforcement is
claimed. A future Live request requires separate explicit approval even if all
offline tests pass.

## Security verification checklist for future implementation

JWT tamper/expiry/issuer/audience/algorithm; refresh replay/revocation/rotation
race; CSRF/Origin/CORS; object/role matrix and list-count leaks; last-admin race;
SQL injection and literal LIKE escaping; password/body limits; XSS in messages;
idempotency/grant expiry/concurrent budget admission/crash recovery; timeout and
refusal cost settlement; secret scan explicit safe files/history; locked
dependency vulnerability review. Current documentation review is not a pentest.
