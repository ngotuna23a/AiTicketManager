# Railway deployment - verified hosted Mock demo

**PASS within public HTTP/API scope. STOP AT DEPLOYMENT COMPLETED - OWNER REVIEW GATE.**

- Website: [https://support-web-production-f3d185f1.up.railway.app](https://support-web-production-f3d185f1.up.railway.app)
- Railway project: [https://railway.com/project/5539c040-1454-48fc-95f1-c9712296c4b1](https://railway.com/project/5539c040-1454-48fc-95f1-c9712296c4b1)
- Active deployment: `de717190-1e68-4e46-95fd-2c9cf8dddc07`; status SUCCESS.
- Code branch: deploy/railway-v2.2; runtime source commit
  `9d9de2022f3b20bb62512972fc5ce97fb9b376ed`, based on released
  `4e19953fac70d77467c370c85348b7a636d737bf`. Remote runtime source SHA256 matches
  the allowlisted Git export. Later documentation commits do not change the image.

One Railway Docker service serves React build + FastAPI on the same HTTPS domain.
Website operation does not require the laptop or local servers. Trial expiry,
credit exhaustion or platform outages can still stop it; no permanent uptime SLA.
Deployment source remains separate from main; public demo documentation was
merged via PR #5 on2026-12-10. No release/tag change, paid upgrade or new Core Module.

## Current screenshot / browser pass - 2026-12-10

Seven actual hosted screenshots are now available in the [inventory](screenshots/README.md).
Eight focused read-only Customer/Staff browser checks PASS with0 JS exceptions,
390px without document overflow; Dashboard reload and Staff Admin-route denial
verified. Existing Chrome headless/CDP succeeded after the native browser tool
failed at sandbox initialization; no sandbox/dependency/source change.
No ADMIN interaction, Ticket/account mutation, classification click or persistence
restart was rerun. Existing acceptance-table Browser NOT VERIFIED entries below
refer to the broader interaction/visual/accessibility suite, not this focused pass.
Historical screenshots/test reports remain labeled; both demo roles signed out,
owned headless processes stopped. Evidence: portfolio_ui_refresh in the JSON.

## Serverless and resource verification - 2026-12-08

**PASS:** existing Serverless was applied to the actual deployment, not only the
service setting. Control-plane metadata showed SLEEPING; one finite public HTTPS
acceptance request returned React HTML with HTTP 200 in 8.141 seconds, after which
the same deployment was SUCCESS. No redeploy or configuration mutation was needed.
One replica, 0.5 vCPU / 500,000,000-byte RAM cap; persistent 500 MB Volume at /data
remains attached. This task did not access credentials or modify database records.

No periodic network polling/keep-alive was found in the targeted application and
workflow review; the toast timer only dismisses UI. No cron, tracing or automatic
instrumentation is enabled. No uptime monitor or keep-alive was created. Existing
startup healthcheck / is retained: Railway documents that it does not continuously
poll after deployment. Future external visits/monitors can keep a service awake.

**Hard Usage Limit NOT AVAILABLE within the approved free-credit budget:** current
Trial previously rejected limits without an active subscription, and Railway now
documents a $10 minimum, above the $5 credit ceiling. The proposed workspace-wide
$5 mutation was rejected by automatic approval review before execution because
explicit amount/scope approval was required. No limit was changed. Read-only
research then established that no qualifying limit can be set; no larger limit,
upgrade, payment method or subscription was added. A workspace limit would affect
both projects. Serverless reduces idle compute use but does not guarantee zero
cost: persistent storage can still accrue usage, and credit/Trial expiry can stop
the demo. The first visit may be slow or receive a cold-start 502.

Sources: [Serverless](https://docs.railway.com/deployments/serverless),
[Cost control](https://docs.railway.com/pricing/cost-control),
[Startup healthchecks](https://docs.railway.com/deployments/healthchecks).
Evidence: serverless_verification in RAILWAY_DEPLOYMENT_EVIDENCE.json.
This task changed documentation only; historical automated test results were not
rerun. Browser UI and stable monthly cost remain NOT VERIFIED. No main merge,
commit/push, provider request, Owner configuration change or new service.

## Current public demo access policy

Owner requested simple shared demo accounts for visitors,then explicitly chose
**public CUSTOMER/STAFF only;ADMIN private** after a warning. Automatic approval
review rejected full public ADMIN exposure;that action was not executed.
Separate customer@demo.invalid and staff@demo.invalid accounts now exist;their
intentionally public login details are in README. Existing private bootstrap
ADMIN/STAFF credentials and privileges were not changed or published.

Both public-role logins and admin-API403 enforcement PASS on the public website.
Two synthetic customer-owned tickets were created;one assigned to public STAFF,
Mock-classified and given a support reply;the other remains available to claim.
0 paid operations/Live grants. No code/schema/config/dependency change or new
ADMIN role. Shared demo data can be modified by visitors;fake data only. There
is no automatic reset or permanent sample-data guarantee. Private-account
instructions below remain Owner-only and are separate from the public demo pair.
Any historical statement saying all STAFF credentials are private now refers to
the original bootstrap STAFF;only the new approved shared pair is public.

## Acceptance results

| Acceptance | Status | Evidence |
|---|---|---|
| Remote Docker build and HTTP healthcheck | PASS | Railway SUCCESS; healthcheck / |
| Public HTML/assets and direct routes | PASS | HTTPS200; same-origin JS; login/customer/staff/admin fallback pages |
| CUSTOMER register/login/create/track | PASS | Synthetic public API requests |
| Ticket ownership / IDOR | PASS | Other CUSTOMER foreign Ticket404; admin/dashboard403 |
| STAFF claim/classify/reply | PASS | Unassigned process403, claim succeeds; structured MOCK source/time; status preserved; reply visible to owner |
| ADMIN assignment/accounts | PASS | Unassign/assign, list/filter/create STAFF, role/state changes |
| Account security | PASS | Last active ADMIN409; old access/refresh401; inactive login denied; reactivation does not restore sessions |
| Human review | PASS | Priority manually changed to LOW; source MOCK retained |
| SQLite/API consistency | PASS | Synthetic Ticket/message metadata matches readonly SQLite probe |
| Restart persistence | PASS | Process replacement verified; Ticket/message/JWT session preserved |
| Redeploy persistence | PASS | New runtime/image redeploy, same Volume records retained |
| Live disabled | PASS | Forced Mock, forbidden provider resolver;0 paid operations/0 Live grants |
| Private material | PASS in scope | New remote-generated JWT/passwords;mode0600;private paths404;known-pattern log scan PASS |
| Prior regression retention | PASS | All366 original backend IDs +44 original frontend tests;8 new backend deployment tests |
| Deployment tests/lint/build | PASS |374 backend +44 frontend;Ruff,TypeScript,build;remote Docker build |
| Browser UI interactions/visual/accessibility | NOT VERIFIED | Known Windows sandbox blocker;not investigated or newly claimed |
| Production readiness / steady monthly cost | NOT VERIFIED | Small hosted demo,not production certification or stable cost forecast |
| Workspace usage limits | NOT AVAILABLE | Railway rejects Trial limits without active subscription;no upgrade/limit claimed |

## Tests / coverage / resolved preparation issues

Full374 backend tests PASS207.06s;44 frontend tests PASS. Original366 backend
(classname,name) pairs retained, all44 previous frontend cases retained. Combined
backend coverage93.46% including93 new deployment-wrapper statements; baseline
core release coverage94.68% remains historical. Runtime wrapper68.80% unit
coverage; startup/operator CLI branches have gaps, supplemented by actual Railway
build/startup/private credential retrieval/restart/redeploy checks. Coverage does
not include frontend or count remote smoke as unit coverage.

Resolved local issues: SSR Node tests initially had no window; guarded browser
origin access and retained44 tests. A naive bundle substring check mistook the
SSR fallback localhost string for the browser API origin; compiled expression
uses window.location.origin in a browser. Railway rejected dotted healthcheck
/openapi.json; existing SPA / with explicit HTTP healthcheck succeeded. CLI did
not discover an explicit SSH key outside ~/.ssh; registered the Owner-approved
new public key via verified GraphQL API and used isolated native OpenSSH. No
existing SSH key/config was read/changed. No sandbox investigation or dependency
installation. Local Docker daemon unavailable; remote Docker build PASS.

## Local verification incident

One unstaged backend-wide Git diff included Owner .env.example once in a local
subprocess/Python buffer. Its contents were not printed,stored,staged,committed
or uploaded;no private file was modified. Owner was notified. The failed guard
was replaced with narrow source paths and explicit template exclusion. Real
.env/provider keys and Owner databases were not read. No content is retained
in this report.

## Cost / capacity

Trial remains unchanged. One replica,0.5GB RAM/0.5vCPU ceiling,500MB Volume,
auto-sleep enabled. Shared credit also funds tuna-shop-demo. Current new-project
usage snapshot approximately$0.00051347;billing may lag.
The brief load-test snapshot reached about214MB RAM. At Railway's documented
$10/GB-month container memory rate,0.214GB kept awake all month is about$2.14
for RAM alone, plus CPU, egress and used Volume. This is an illustrative component
estimate, not a measured monthly bill or a total cap. Auto-sleep changes usage;
actual steady-state projection needs a longer observation period. Resource
ceilings do not enforce a dollar ceiling. No card/subscription purchase.

Usage limit attempts were rejected (alerts minimum$5;then active subscription
required). No workspace hard/soft limit was installed or modified, and the old
project's limits/services are unchanged. Trial credits/expiry apply. Owner must
review Railway Usage before relying on this CV link long-term. No automatic
upgrade or budget expansion is authorized.

## Private ADMIN/STAFF access

Owner explicitly approved one new SSH key for Railway. Private key is only at
`artifacts/railway-deploy-20261208/railway-demo-ed25519`, Git ignored and Windows
ACL restricted to the current Owner account. It was never uploaded; only its
public key was registered. No private Owner/bootstrap password,JWT or provider key is in Git,logs or reports.
The separately approved shared CUSTOMER/STAFF demo password is intentionally
public in README;it is not an Owner/provider credential. Preserve this private key securely; losing it requires registering
another Owner-authorized key. Do not share privileged demo accounts publicly.

From D:\AI-Ticket-Management, run privately (not in a recorded/shared terminal):

```powershell
& 'C:\Windows\System32\OpenSSH\ssh.exe' -F NUL `
  -o BatchMode=yes -o IdentitiesOnly=yes -o IdentityAgent=none `
  -o StrictHostKeyChecking=accept-new `
  -o UserKnownHostsFile=./artifacts/railway-deploy-20261208/railway-known-hosts `
  -o GlobalKnownHostsFile=NUL `
  -i ./artifacts/railway-deploy-20261208/railway-demo-ed25519 `
  f002cd30-7b60-40bc-86f5-92401eefd67d@ssh.railway.com `
  'cd /app/backend && python -m app.railway_runtime credentials'
```

This verified operator command displays generated demo ADMIN/STAFF access only;
never JWT/provider keys. Output stays private: do not paste in chat/README/logs.
The bootstrap file holds initial credentials and is not an account reset tool.
Account deactivation/role changes remain authoritative;no automatic reset.

## Restart / redeploy / pause

Use Railway project -> support-web -> Deployments/Settings, or explicit CLI:

```powershell
railway restart --project 5539c040-1454-48fc-95f1-c9712296c4b1 --service support-web --environment production --yes
railway redeploy --project 5539c040-1454-48fc-95f1-c9712296c4b1 --service support-web --environment production --yes
```

To pause safely, open this exact Railway project URL above -> support-web ->
Deployments -> select the active deployment -> Remove. This stops the running
service; keep the Volume. Confirm the project/service name before acting. No
pause or volume deletion was performed during this delivery. Restart/redeploy
preserve /data and secrets;never delete the Volume to pause. Redeploy availability
is subject to Railway image retention;future source uploads must use the same
sanitized allowlist/ignore rules. No automatic GitHub main deployment is configured;
this deployment uses a reviewed CLI Git-export snapshot from the deployment branch.

## Manual browser checks still required

1. Open the public URL on desktop/mobile;register a fake CUSTOMER and create/track
   a Ticket. Refresh and open its direct URL.
2. Owner privately logs in as STAFF:claim,Mock classify,review labels and reply.
3. Owner logs in as ADMIN:assign/unassign,open Accounts,create a synthetic STAFF,
   change role/active state and observe sign-in requirements. Keep one active ADMIN.
4. Confirm forms,toasts,loading/errors,keyboard/responsive layout visually.

HTTP/API checks pass;these manual UI steps remain NOT VERIFIED. Public users
must use fake data only. No provider calls or additional functional work follows.
Machine-readable [evidence](RAILWAY_DEPLOYMENT_EVIDENCE.json) contains safe results.

---
## Historical pre-deployment design / pending-status snapshot

# Railway deployment - v2.2.0

Status: build/public HTTP verification pending. Branch deploy/railway-v2.2;
baseline4e19953fac70d77467c370c85348b7a636d737bf. Core services/schema/dependency
pins remain unchanged. One Docker service serves the existing React production
build and FastAPI v2 on one HTTPS origin; only deployment composition and the
production frontend API-origin default are additive. No extra business module.

## Infrastructure and security

- Separate project ai-customer-support-demo / service support-web; existing
  tuna-shop-demo unchanged. No paid upgrade, payment method or added DB service.
- New500MB Railway Volume mounted /data, one replica,0.5GB memory/0.5vCPU ceiling,
  auto-sleep enabled, HTTP healthcheck /,3 bounded restart retries.
- JWT and explicit random synthetic ADMIN/STAFF credentials generated inside the
  Railway runtime at first startup, stored only in mode0600 /data/.demo-secrets.json.
  JWT is stable across restart/redeploy. File is outside static assets; no HTTP
  route returns it. No real provider key/.env/Owner DB read or uploaded.
- Existing Argon2id/bootstrap creates a NEW support-demo.db; unknown existing
  files and partial/corrupt state fail closed without reset or migration.
- Secure HttpOnly SameSite=Lax refresh cookies, exact HTTPS FRONTEND_ORIGIN,
  frontend same-origin API calls. Existing CSRF/JWT/RBAC/ownership policies retained.
- Mock forced in runtime settings; Live approval/grant disabled, credential
  resolver forbidden. No Claude/Gemini key, request, fallback or Live grant.
- Upload uses an explicit Git-export allowlist, separate clean payload directory,
  .dockerignore and .railwayignore. Excludes .env/templates/databases/logs/.git/
  credentials/artifacts and Owner private changes. Docker COPY paths explicit.

## Cost

Trial at preflight; existing workspace usage approximately$0.03551. CLI monthly
estimate was not a stable monthly forecast (partial-day billing period). Railway
rejected usage alerts/limits: active subscription required (alert minimum$5).
No limit claimed as configured, no upgrade performed. Trial credit bounds apply
workspace-wide, including the old project. One small sleeping web service plus
used Volume/egress consume shared credit.0.5GB is a resource ceiling, not measured
monthly usage. Exact steady-state cost requires observing Railway usage/metrics.
Trial expiry/credit exhaustion can take the public site offline; no perpetual
availability guarantee or provider invoice hard cap is claimed.

## Verification before upload

374 backend +44 frontend tests PASS (all410 original cases retained;8 deployment
cases). Original366 backend case IDs retained. Backend coverage93.46% including
new runtime (vs94.68% prior; startup/SSH CLI execution is not fully unit-covered).
Existing core app coverage retained; runtime unit coverage68.80%; real cloud
startup/restart/HTTP acceptance to be recorded after deployment. Ruff/typecheck/
build PASS. Initial frontend SSR window guard failure fixed; final44 PASS.
Docker daemon unavailable locally; actual Docker build will be verified on Railway.
No new dependency or schema change. Browser UI NOT VERIFIED due known sandbox;
HTTP/API smoke will be used. No sandbox repair. Do not claim public success yet.

## Operator access (private; never publish privileged credentials)

In the linked project, an authorized Owner can run:

```powershell
railway ssh --service support-web --identity-file ./artifacts/railway-deploy-20261208/railway-demo-ed25519 -- python -m app.railway_runtime credentials
```

This explicit operator command displays only generated demo ADMIN/STAFF access,
never JWT/provider keys. Run privately; do not paste output in chat, README,
logs or screenshots. It is never called at startup or through an HTTP endpoint.
Do not deactivate the only usable ADMIN or share its credentials publicly.
Public visitors may create synthetic CUSTOMER accounts; use fake data only.

## Management

Railway project Settings/service panel: inspect Deployments/Usage/Volume; Restart
restarts the running container, Redeploy rebuilds the selected source while
keeping /data. Railway restart CLI targets only support-web. Pause/remove the
active deployment when not needed; keep the Volume, never delete it as a cost
shortcut. A sleeping service may have a cold-start delay. Existing project and
shared usage limits must not be changed as part of this deployment.

## Official references

- https://docs.railway.com/builds/dockerfiles
- https://docs.railway.com/cli/up
- https://docs.railway.com/volumes
- https://docs.railway.com/volumes/reference
- https://docs.railway.com/cli/usage
- https://docs.railway.com/pricing/free-plan

Gate target: DEPLOYMENT COMPLETED - OWNER REVIEW GATE. Do not merge main or move
release tags. Public URL and post-deploy acceptance results will be appended only
after verified success.
