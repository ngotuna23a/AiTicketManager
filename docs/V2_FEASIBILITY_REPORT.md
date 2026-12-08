# AI Customer Support System — v2.0 Feasibility

Current checkpoint2026-12-08: **GO WITH CONDITIONS**, implemented offline on
`feature/v2.0-customer-support` from released baseline
`8d938195124659a2d8973aa86c96fce7abdf4925`, under subsequent Owner approval.
The v2.0 subset works locally without v2.1/v2.2.228 backend/14 frontend tests,
lint/typecheck/build, both UI lanes and independent review Round2 PASS.
[Implementation report](V2_IMPLEMENTATION_REPORT.md) records measured evidence
and residuals. Claude Live, actual cost/accuracy and production deployment remain
NOT VERIFIED. Stop at **V2.0 Final Implementation Review Gate**, no publication.

---
## Archived feasibility and staged estimates

Date: **2026-12-08 (Asia/Bangkok)**. Decision: **GO WITH CONDITIONS for staged
delivery**, not permission to implement or call a provider now. Owner requested
three independently usable releases; this revision supersedes the earlier
all-at-once v2.0 scope and estimate allocation.
Baseline: `735e3cf59a9c93a77e0f94984d969ed7a4bab204`.

## Feasibility and scope

The current React/TypeScript/Vite SPA, FastAPI, SQLAlchemy/SQLite and 3-tier
backend can support a small single-organization support MVP. Reuse ticket
workflow, filtering, charts and classification abstractions. Authentication,
ownership, conversation history, staff assignment and cost accounting require
real schema/API additions; they cannot safely be treated as UI-only changes.
They are proposed here for Owner design approval, not applied to v1.

| Capability | Reuse / proposed addition | Feasibility |
|---|---|---|
| Authentication / RBAC | Argon2id, JWT access + revocable refresh sessions, server-side role/ownership checks | Feasible; highest security effort |
| Customer | v2.0 own tickets/status; v2.1 public thread | Feasible with scoped queries |
| Staff | v2.0 existing queue/workflow/classification; v2.1 claim/assignment/replies | High reuse; staged permission policy |
| Admin | v2.0 authenticated ADMIN using shared staff shell; v2.2 account/role management and dedicated dashboard | Role security does not depend on a separate Admin Portal |
| Multi-provider classification | Preserve Mock/Gemini; add Claude adapter behind existing classifier abstraction | Feasible offline; Live NOT VERIFIED |
| Cost protection | Durable reservation/settlement ledger + explicit Owner grants | Feasible; not a vendor billing guarantee |
| SQLite | Short transactions, scoped indexes, optimistic writes, one API process initially | Suitable for portfolio scale; no high-write/SLA claim |

Excluded from MVP: attachments, email/SMS, password-reset email, email verification,
social login, MFA, internal notes, realtime chat/WebSockets, RAG, agents/tools,
autonomous replies/resolution, billing, multi-tenant SaaS and production hosting.
Forgotten passwords need an Owner-operated recovery procedure before real public
use; this MVP is not approved for such deployment.

## Optimized release boundaries and standalone operation

| Release | Minimum usable product | Deliberately deferred |
|---|---|---|
| **v2.0** | Register/login/logout, secure password/JWT/refresh, backend CUSTOMER/STAFF/ADMIN RBAC, own-ticket Customer Portal, authenticated reused staff queue/dashboard/detail/CRUD/human AI review, Haiku adapter plus budget guard | No conversation, assignment, Admin Portal or general account-management UI/API |
| **v2.1** | Everything in v2.0 plus immutable public conversation and atomic claim/assignment; authorization updated to assigned staff for mutations | Dedicated Admin Portal/account management remains deferred |
| **v2.2** | Everything in v2.1 plus account/staff/role/activation management and dedicated Admin Portal/aggregate dashboard | No extra modules or infrastructure |

v2.0 CUSTOMER can create/list/read only own requests and track status. All active
STAFF can handle the shared queue until assignment exists; ADMIN uses the same
staff shell with explicit admin-only permissions such as deletion. Customer
creation never invokes AI. Public registration always creates CUSTOMER. Initial
ADMIN and STAFF are provisioned by a **first-run bootstrap for a NEW demo/test
DB**, not a public privilege endpoint or general account-management feature.
No future v2.1/v2.2 tables/endpoints are needed for v2.0 to start or work.

v2.1 adds assignee/message fields/tables through its own versioned migration.
Existing requests start unassigned and remain readable/claimable; mutation by
STAFF then requires assignment to self. ADMIN can reassign in the shared ticket
detail without needing the later Admin Portal; a minimal active-staff directory
DTO (ID/display name only) is designed at that phase if needed for the selector.
Conversation is plain-text public replies, not realtime chat. v2.2 adds account
management with last-active-admin and session-revocation safeguards. Every release
has its own tests, migration fixtures, setup instructions and Owner release gate.
Each version is a cumulative, self-contained SPA/API deliverable that can start
from a fresh DB using its own migration chain; no older version's running server
or later portal is needed. Upgrading an existing real DB remains separately gated.

The eight earlier `docs/v2/` artifacts are the **full-upgrade blueprint/backlog**,
not authority to implement every table or operation in v2.0. The staged plan
controls scope. Before each implementation, derive/review that release's concrete
ERD/OpenAPI/UI subset; no forward dependency on a deferred feature is accepted.
Keep the existing v1 factory/119 tests isolated; secured v2 exposes no legacy
unauthenticated bypass. Versioned `/api/v2` contracts evolve additively for
v2.1/v2.2 with explicit security-policy changes, not a new tech stack.

## Effort, critical path and parallel opportunities

| Delivery | Human-only engineering effort | AI-assisted engineering effort |
|---|---:|---:|
| v2.0 | **48–68 hours** | **24–36 hours** |
| v2.1 (incremental) | 16–24 hours | 9–14 hours |
| v2.2 (incremental) | 12–20 hours | 7–12 hours |
| Full upgrade total | **76–112 hours** | **40–62 hours** |

These are planning ranges, not measured productivity or guarantees. AI-assisted
effort includes human design/security review, integration, running tests, fixing
failures, docs and contingency; it is not unattended AI runtime. A single engineer
with an assistant should plan roughly3–5 focused days for v2.0. Approval waits,
dependency/network problems, deployment, real-data migration and Live provider
verification are excluded. If measured progress exceeds the range, defer only
noncritical polish; never drop auth/ownership/key/budget tests to hit a date.

Critical path: **approve release-specific contract → users/session foundation →
backend RBAC and ownership → customer/staff integration → guarded Claude path →
full regression/security/UI verification → Owner review**. AI fake-transport
work and budget arithmetic tests can begin after the classifier contract is
fixed, alongside auth development; final integration still depends on auth.

Reusable work: current 3-tier patterns, ticket queries/sorting/pagination,
workflow, charts, DTO validation, Mock/Gemini abstraction, ID handling, toast/states,
119+5 tests and offline CI. Reuse does not mean placing authentication solely in
the frontend or reusing auth-free v1 routers in the v2 deployment.

Parallelizable work packages after contract approval: frontend views against
fake DTOs; backend auth/ownership; Claude transport/budget unit fixtures; test-data
and documentation. Integrate ownership before customer UI goes usable. Multiple
people/agents are not assumed or launched by this plan, and parallel work does
not subtract required security review hours or make summed effort equal elapsed
time. No 4-hour full-upgrade claim is made.

## Official Claude research (checked 2026-12-08)

| Question | Verified documentation / design decision |
|---|---|
| Model | Claude API ID **`claude-haiku-5-5`** is documented and active; only this Claude model is allowed. [Model specifications](https://platform.claude.com/docs/en/models/haiku-5-5/overview) |
| SDK | Official Python package `anthropic`, `Anthropic`/async client. Python 3.10+ is documented; current Python 3.13 is within that declared range. Exact dependency resolution remains NOT VERIFIED. [SDK repository](https://github.com/anthropics/anthropic-sdk-python) |
| Existing key | SDK normally looks for `ANTHROPIC_API_KEY`; future settings explicitly pass the already-configured `CLAUDE_*` key to `api_key`. No key copy, reentry or env rewrite. [SDK getting started](https://raw.githubusercontent.com/anthropics/anthropic-sdk-python/main/README.md) |
| Retry / timeout | SDK documents default two retries and 10-minute timeout. Set `max_retries=0`, explicit 30-second timeout and application attempt count 1; test transport attempt counts. [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) |
| Structured result | JSON Schema at `output_config.format`; Python `messages.parse(..., output_format=PydanticModel)` translates it. Refusal or token truncation can fail schema; validate locally and do not auto-retry. [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) |
| Request options | Omit `temperature`, `top_p`, `top_k`. Default adaptive thinking exists; use low effort and a finite total output cap including thinking. Do not assume a prompt disables thinking. [Model guide](https://platform.claude.com/docs/en/models/haiku-5-5/overview), [effort](https://platform.claude.com/docs/en/build-with-claude/effort) |

Documented prices per million tokens: input/output **$0.10/$0.50** for prompts up
to 100,000 tokens, **$0.50/$2.50** above that threshold. Revalidate at the future
Live approval gate; price/model availability can change. No caching, tools,
batch, long-context workload or other paid model is proposed. [Official pricing](https://platform.claude.com/docs/en/about-claude/pricing)

Existence in public documentation does not establish this Owner account's access,
valid credentials, regional availability, latency, classification quality or an
SDK-compatible locked installation. Those are **NOT VERIFIED**; no Live request,
model-list request or account-console action occurred here.

## Configuration contract — proposed, not read from private configuration

The Owner confirms key and `CLAUDE_*` variables already exist. Names below are a
design contract, not a statement about their current names/values. During an
approved implementation, a private runtime resolver should reuse configured
values and report only missing/invalid setting names. If a naming mismatch exists,
adapt the resolver; do not ask for another key or silently edit `.env`.

| Proposed setting | Rule |
|---|---|
| `AI_MODE` | `mock` by default for development/tests/CI; explicit `claude` or retained `gemini` only when approved |
| `CLAUDE_API_KEY` | Backend-only secret; explicit SDK argument, never VITE/browser/DTO/log/CLI argument |
| `CLAUDE_MODEL` | Allow only `claude-haiku-5-5`; reject other Claude models before network |
| `CLAUDE_TIMEOUT_SECONDS` | Finite, proposed 30; hard upper bound 60 |
| `CLAUDE_MAX_TOKENS` | Proposed 1024 total output tokens; hard bounded; truncation is an error |
| `CLAUDE_MAX_RETRIES` | Must be 0; application max attempts 1 |
| `AI_BUDGET_USD` (if present) | At most a proposed cap; never proof that enforcement exists |
| JWT secret / issuer / audience / origins | New separate auth configuration at implementation time; never reuse provider key |

Claude is the primary approved Live option in v2; Mock remains default. Keep
Gemini code, but neither existing Gemini settings nor a failure grants permission
to call it. Provider choice cannot come from arbitrary browser input or trigger
automatic paid fallback. No Sonnet/Opus IDs in allowlists.

## Budget Guard: target maximum USD 5

See [security and budget design](v2/SECURITY_MODEL.md). Proposed total cap is
5,000,000 microUSD, with 4,000,000 usable and 1,000,000 safety reserve. An `.env`
number does not enforce this. Required controls are persistent accounting,
atomic reservation, fixed model/rate card, bounded payload/output, explicit
Owner request grants, no retries, and fail-closed unknown billing.

Illustration only: 2,048 input + 512 output tokens at the lower published tier
cost $0.0004608 before other charges. This is not a request quotation, token
bound or evidence of actual spend. Thinking and provider overhead must be
accounted for; character-count divided by four is not a safe Vietnamese bound.

The application cannot limit external uses of the same key, price changes or
unreported vendor charges. Before enabling Live, Owner should isolate the API
workspace/key where possible, confirm provider billing controls, and approve a
small measured request budget. If a defensible upper bound including all billable
units cannot be established, **deny Live**; v2 can still run with Mock. No claim
of an enforced global $5 invoice cap is made. No budget guard exists in v1.

## Risk assessment

| Risk | Impact / likelihood | Mitigation / approval condition |
|---|---|---|
| IDOR / role escalation | Critical / medium | Backend ownership predicates, deny by default, cross-role integration matrix |
| Refresh theft / CSRF / XSS | High / medium | HttpOnly rotation, Origin+CSRF validation, in-memory access token, no unsafe HTML |
| Public signup without email verification/recovery | High / known boundary | Local portfolio use; generic login failures, throttle; real public deployment needs a separate recovery/identity decision |
| Unsafe legacy API bypass | Critical / medium | Separate v2 entry point exposes only secured versioned routes; never mount legacy routers there |
| Legacy ownership / rollback | High / high | New DB, explicit import mapping and Owner-approved snapshot rehearsal; no in-place default |
| Budget race / timeout charging | High / medium | Atomic ledger + grants; uncertain spend held; no paid fallback or implicit retry |
| Haiku access/SDK/pricing mismatch | Medium / unknown | Official sources checked; pinned dependency/transport tests later; no Live assumption |
| Prompt injection / private data | High / medium | Untrusted ticket text, fixed classification schema, no tools/secrets in prompts, human review |
| SQLite contention | Medium / medium | Single process initially, short transactions, bounded queries/indexes, 409/503 handling |
| Mock quality | Medium / known | Keep honest baseline/holdout metrics; do not use labels for automatic high-risk actions |
| Estimate overrun | Medium / medium | MVP boundaries; auth/data safety before polish; stop if new architecture needed |

## Approval conditions and conclusion

**GO WITH CONDITIONS**: approve the proposed versioned security/API/schema design,
new-database migration approach, role policy and phased estimates before coding.
Approve any future dependency installation separately. Keep Live disabled until
Owner approves a bounded request budget and budget enforcement is tested offline.
No plan assumes a key must be reentered. Password recovery/public deployment,
SQLite scaling and vendor invoice controls remain stated limitations.

The original76–112-hour range remains the **human-only full-upgrade** estimate,
not the first release. The staged v2.0 target is24–36 AI-assisted hours with
security/testing preserved. A production-grade multi-tenant platform remains
outside these estimates. Detailed phase allocation and minimum AC are in the
implementation plan.

Blueprint: [implementation plan](V2_IMPLEMENTATION_PLAN.md),
[requirements](v2/REQUIREMENTS.md), [UI/UX](v2/UI_UX.md),
[architecture](v2/ARCHITECTURE.md), [data/migration](v2/DATA_MIGRATION.md),
[security](v2/SECURITY_MODEL.md), [OpenAPI 3.0](v2/openapi.yaml),
[UML](v2/UML.md), [test strategy](v2/TEST_STRATEGY.md).

Static design verification: OpenAPI3.0.3 passes the installed validator (13 paths,
19 unique operations); protected operations inherit bearer authentication and
cookie endpoints declare refresh+CSRF requirements. Relative links and known
secret-pattern checks pass for the17 explicit candidate documents. These checks
do not prove implementation, model access or resistance to attacks. No application
test was rerun. Owner-modified template/private env files were excluded.

Current v2 state: design only, no v2 source, dependency installation, env inspection,
DB migration or Live call. The separately approved v1 release is tracked in its
packet/handoff. **Stop at V2.0 Implementation Approval Gate.**
