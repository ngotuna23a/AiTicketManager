# Screenshots

## Current hosted demo - 2026-12-10

Actual Chrome headless captures of the Railway deployment, not generated mockups.
Public shared CUSTOMER/STAFF accounts and synthetic demo data only; no private
ADMIN, credential form values or provider response. Images were visually inspected.
Desktop viewport1440x1000; mobile390x844, full-page capture (table scroll is internal).
Responsive screenshots do not establish comprehensive mobile/WCAG certification.

| Screen | PNG dimensions |
|---|---|
| [Login form](v2-2-hosted-login.png) | 1440 x 1000 |
| [Customer ticket list](v2-2-hosted-customer-tickets.png) | 1425 x 1015 |
| [Customer conversation](v2-2-hosted-customer-conversation.png) | 1425 x 1532 |
| [Customer mobile390px](v2-2-hosted-customer-mobile.png) | 390 x 1320 |
| [Staff shared queue](v2-2-hosted-staff-queue.png) | 1425 x 1232 |
| [Assignment, saved Mock result and conversation](v2-2-hosted-staff-ticket.png) | 1425 x 1599 |
| [Staff dashboard](v2-2-hosted-staff-dashboard.png) | 1425 x 1324 |

[Dashboard](v2-2-hosted-staff-dashboard.png) is embedded in the project README.
Eight focused checks PASS: Customer login/list, own detail/conversation, Staff
login/list, assignment/saved classification/conversation rendering, dashboard,
reload, denied Admin route, and sign-out. Zero JS exceptions; no document overflow
at390px. Capture inspected existing classification; it did not click Classify,
send a message, claim/assign work or modify accounts. Both roles signed out and
only owned isolated browser processes were stopped. No dependency or source change.

Native computer/browser tooling failed at Windows sandbox initialization; the
existing headless Chrome/CDP path succeeded. This is current read-only browser
evidence, not a rerun of the historical full workflow/ADMIN test suite.

SHA256 hashes, exact dimensions, checks and cleanup evidence are in
[deployment evidence](../RAILWAY_DEPLOYMENT_EVIDENCE.json), portfolio_ui_refresh.
Shared demo data may change after capture.

## Historical images

All PNGs without the v2-2-hosted- prefix are retained unchanged as earlier synthetic
UI evidence. v2-* images predate v2.1/v2.2 Conversation/Assignment/Accounts; module-*,
portfolio-* and unprefixed images describe earlier v1 iterations. Do not present
them as current screenshots. Existing reports link to those original paths.
