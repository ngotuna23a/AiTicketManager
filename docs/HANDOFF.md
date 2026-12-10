# Maintainer handoff - 2026-12-10

## Safe environment templates - 2026-12-10

Owner approved updating and publishing backend/frontend example configuration.
Legacy/v2 process settings are labeled; provider keys and JWT/grant placeholders
remain empty. Mock/Live-disabled defaults retained; frontend now explicitly uses
VITE_APP_VERSION=v2. Unsupported Claude tuning variables are comments, not knobs.
Real .env files, Railway settings and databases are unchanged. Template/config
validation and11 provider-configuration regressions PASS offline. Exact-HEAD
hosted CI is recorded in the final publication receipt.


**Core development complete. Stop at documentation / Owner review.**

## What is running

- [Website](https://support-web-production-f3d185f1.up.railway.app): hosted Mock demo,
  independent of laptop; shared CUSTOMER/STAFF logins in the project README.
- ADMIN/bootstrap access stays private. Never publish private handoff files,
  provider keys, JWT signing material, SSH private keys or database files.
- [Railway project](https://railway.com/project/5539c040-1454-48fc-95f1-c9712296c4b1):
  one support-web service, Volume /data, Serverless,1 replica,0.5 vCPU/0.5GB cap.
  [Operator/restart/cost guide](RAILWAY_DEPLOYMENT.md).
- Mock forced; paid Live admission disabled. No new provider request.

## Git and pending local work

Main after approved docs-only PR #5:
5ca44dbbc40084d8432a17179c98221d6e0a1793.
[Hosted CI PASS](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48458294802).
Release v2.2.0 remains at4e19953fac70d77467c370c85348b7a636d737bf; tags unchanged.
Deployment runtime source is9d9de2022f3b20bb62512972fc5ce97fb9b376ed.

Owner approved docs/image commit and push to main on2026-12-10. An isolated
worktree from main5ca44db publishes exactly20 whitelisted Markdown/JSON/PNG files,
including the Serverless notes and screenshot cleanup. Final SHA and hosted CI
result are supplied in the delivery receipt. Deployment application code is not
included. Owner backend/.env.example is a separate preexisting change, excluded
from staging/diffs. No Owner checkout/reset or hosted redeploy is required.
Future source/deployment changes still require their own scope and approval.

## Verification and limitations

[TEST_REPORT](TEST_REPORT.md) distinguishes historical410 core /418 deployment
regressions from the new8-check read-only browser pass. Seven actual hosted UI
screenshots were inspected; Customer390px view has no document overflow. ADMIN
interaction, write flows, full keyboard/WCAG/load and production certification
were not rerun. Native browser tool failed at Windows sandbox initialization;
existing Chrome headless/CDP succeeded without changing sandbox or dependencies.

No Owner .env, private credentials or Owner DB were read/changed in this task.
Screenshot login/logout touched only the deliberately public demo accounts; no
Ticket/account mutation or Classify click. Isolated browser sessions logged out,
owned Chrome processes stopped. Historical local-verification incident remains
in the archived history and deployment evidence; it is not erased by this summary.

Trial expiry/credit can stop the demo; Volume usage continues while sleeping.
No qualifying free-budget Hard Usage Limit is configured. Never upgrade a plan,
create Live grants, change Owner configuration or add modules without approval.

[Documentation index](README.md) | [Screenshot inventory](screenshots/README.md) |
[Complete prior handoff](archive/HANDOFF_HISTORY_2026-12-10.md).

Cleanup validation:12 Markdown files have no missing local link targets;3 archives
reconstruct original content exactly. Screenshot SHA256 and known-secret-pattern
checks PASS. Owned headless debug listeners are closed. No file was deleted.
