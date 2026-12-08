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
railway ssh --service support-web python -m app.railway_runtime credentials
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
