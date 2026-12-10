# Verification summary - 2026-12-10

## Automated evidence (historical, not rerun for documentation cleanup)

| Scope | Tests | Backend combined coverage | Evidence |
|---|---|---|---|
| Released core / main |366 backend +44 frontend =410 PASS|94.68%|[v2.2 evidence](V2_2_TEST_EVIDENCE.json), [main CI48458294802](https://github.com/ngotuna23a/AiTicketManager/actions/runs/48458294802)|
| Separate deployment implementation |374 backend +44 frontend =418 PASS|93.46% including new startup wrapper|[Railway evidence](RAILWAY_DEPLOYMENT_EVIDENCE.json)|

CI includes Ruff, secret-pattern scan, backend tests/coverage, Mock evaluation,
frontend tests, TypeScript and production build. Existing migration/rollback,
RBAC/ownership, last-admin concurrency, session revocation/reactivation and
assignment regressions remain covered by those recorded suites. Coverage excludes
frontend and browser interaction. No new full automated run was needed for image
and Markdown changes; do not present old runs as newly executed.

## Focused hosted browser pass - 2026-12-10

Existing Chrome headless via the repository's CDP helper; actual Railway URL,
shared synthetic CUSTOMER/STAFF accounts,1440px desktop and390px mobile.
Native browser automation remained blocked by Windows sandbox initialization;
headless Chrome worked without installing dependencies or changing sandbox.

| Check | Result |
|---|---|
| CUSTOMER login and own-ticket list |PASS|
| CUSTOMER own detail/conversation view |PASS|
| STAFF login and shared queue |PASS|
| STAFF assignment, saved Mock result and conversation render |PASS|
| STAFF dashboard KPI/chart rendering |PASS|
| Dashboard reload/session restoration |PASS|
| STAFF denied /admin/accounts in UI |PASS|
| Sign-out after each role |PASS|

Seven real screenshots captured and visually inspected;0 JS exceptions recorded.
Mobile document width<=390px; wide ticket table intentionally scrolls internally.
[Image inventory](screenshots/README.md) and
[allowlisted hashes/check evidence](RAILWAY_DEPLOYMENT_EVIDENCE.json) under
portfolio_ui_refresh. Owned headless processes stopped; final sessions logged out.
No Ticket/message/account data mutations, Classify click or provider request.

## Not reverified / limitations

- ADMIN screens/interactions; Customer creation, claim/assignment, sending messages,
  changing account state, fresh restart/redeploy or comprehensive browser regression.
- Current provider advisory feeds, production/load/penetration/WCAG certification.
- Claude Live; no new request and no conclusion about key/adapter failure.
- Historical39 UI groups and earlier API/restart/deploy results remain historical.

[Full previous test report](archive/TEST_REPORT_HISTORY_2026-12-10.md) retains all
prior failures, fixes and test checkpoints. No historical evidence was removed.

Documentation checks PASS:12 Markdown files with no missing local link targets,
3 histories reconstruct original content,7 PNG hashes validated, changed-doc
known-secret-pattern scan clean, no application/dependency diff. This is a scoped
pattern check, not proof that every possible secret is absent.
