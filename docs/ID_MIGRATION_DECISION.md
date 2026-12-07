# Ticket identifier decision

Date: 2026-12-06. Owner approved AUTOINCREMENT **for new databases only**.
No migration of an existing/Owner database is authorized or executed.

## Verified behavior and compatibility

- Baseline SQLite generated id=1 after create/delete/create. Stale URLs may refer
  to a new record. This is independent of JavaScript precision.
- Backend accepts positive signed-64 IDs and emits exact numeric JSON. JavaScript
  Number(9007199254740993) becomes 9007199254740992.
- Frontend now keeps decimal strings internally; native JSON source context
  preserves numeric tokens. Older browsers fail closed for unsafe integers. HTTP
  schema and signed-64 bounds remain unchanged.
  See [JSON.parse source context](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON/parse).
- New Ticket tables use SQLite AUTOINCREMENT; generated committed IDs are not
  reused after deletion. Gaps remain normal. SQLite's maximum rowid is unchanged;
  exhausting the signed-64 sequence is outside ordinary demo operation.
- SQLAlchemy create_all never changes existing DDL. Existing databases retain the
  baseline reuse behavior. Merely restarting does **not** fix this finding there.

## Future migration proposal — do not execute at this gate

The Owner must approve a target database, maintenance window and rollback plan.
This is a procedure proposal, not a runnable automatic migration.

1. Identify the exact DB path/configuration without displaying secrets. Stop only
   the approved server and ensure no writers remain. Back up using SQLite's backup
   API (including committed WAL content); verify the backup opens and integrity_check.
2. Rehearse on a copy first. Save schema, row counts, per-row content digest, foreign
   keys, indexes, triggers and the maximum existing Ticket ID. Check integrity and
   foreign_key_check before migration. Reject unexpected schema, do not guess.
3. In an explicit transaction, rebuild tickets with exactly the approved columns,
   CHECK/FK constraints and INTEGER PRIMARY KEY AUTOINCREMENT. Copy all columns
   explicitly, preserving IDs/timestamps/content; restore all required indexes and
   triggers. Preserve Category rows and links. Follow SQLite's official rebuild
   procedure rather than editing sqlite_master directly.
4. Verify sqlite_sequence >= the maximum committed ID. Historical deleted IDs
   cannot be recovered from current rows: if an older high-water mark matters,
   determine an approved sequence floor before migration. AUTOINCREMENT cannot
   undo past reuse or repair stale URLs already pointing at replacements.
5. Compare content digests/counts; run integrity_check and foreign_key_check. Test
   CRUD/nonreuse/classification on a rehearsal copy. Roll back on any difference.
6. Owner reviews evidence before the maintenance run. Retain the verified backup;
   restore it offline if startup/verification fails. Never reset sqlite_sequence
   to recycle IDs; never delete the Owner DB to recreate schema.

References: [SQLite AUTOINCREMENT](https://sqlite.org/autoinc.html),
[SQLite generalized ALTER TABLE procedure](https://sqlite.org/lang_altertable.html#otheralter).
