# v2.0 approved implementation scope

Owner approval:2026-12-08. Baseline v1.0.0
8d938195124659a2d8973aa86c96fce7abdf4925. Research/baseline PASS; this document
narrows the earlier full-upgrade blueprint. No v2.1/v2.2 feature is authorized.

API:12 operations — register/login/refresh/logout/me; ticket create/list/detail/
patch/delete; classify; shared-queue stats. No users/admin-management, messages,
assignment endpoints or schema fields. CUSTOMER registration fixes role server-
side. Only customers create tickets; STAFF handles the whole queue and edits
status/priority/category; ADMIN additionally edits request text/deletes tickets.
Foreign customer IDs return404 before mutation permission checks, own mutation403.
Dashboard is STAFF/ADMIN only. IDs are canonical positive signed64 strings.

Separate v2 factory and ORM metadata, only secured /api/v2 routes. Preserve v1
factory/tests as a compatibility lane. New v2 DB only; startup can reopen a known
current v2 schema, never migrate existing legacy/unknown files. First-run CLI
prompts for initial ADMIN/STAFF credentials on a new DB; no default passwords,
public privileged registration or general account management.

Mandatory auth:Argon2id, short HS256 JWT with separate configured signing secret,
active DB session/current role per request; opaque hashed rotating refresh,
session-bound CSRF cookie/header plus exact Origin, logout revocation, persistent
throttle, request-size limits, generic errors and no token storage in browser.

Mock default, no provider key lookup at startup or while Live disabled. Claude
uses exact claude-haiku-5-5 only; fixed HTTPS endpoint, timeout,SDK retries0 and
one physical request guard. Existing Mock/Gemini kept. Live runtime approval,
persisted Owner grant and verified pricing/cost bound are independent gates.
Atomic durable reservations/caps/idempotency protect USD5 target; uncertain
billing stays reserved. No paid fallback and no claim of a vendor invoice cap.
All Claude tests use fake keys/transports; no actual .env is loaded.

Definitions and regression strategy in the staged plan remain mandatory. Full
blueprint sections mentioning assignment/conversation/account management are
future backlog; this scope and concrete v2.0 contract take precedence. Required
final gate:V2.0 Final Implementation Review Gate. No commit/push/release/Live or
Owner DB operation permitted.
