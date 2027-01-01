---
name: db-migration-safety
description: Plan, write, and review safe database schema and data migrations for production — expand/migrate/contract sequencing, lock-aware DDL, batched resumable backfills, indexes built concurrently, constraint and NOT NULL rollouts, rollback and recovery plans, validation queries, and app-deploy ordering. Use when changing tables, columns, indexes, constraints, or backfilling data on a live database.
---

# Database migration safety

A migration is safe when it can run on a live database without blocking traffic
or losing data, and when the application can be deployed before, during, and
after it without errors. Design for **zero or minimal downtime** and a tested
way back.

Safety boundary: never run destructive DDL, large backfills, or "test" queries
against production data without explicit approval and a verified backup. Prefer
staging or a restored copy first. Use read-only validation queries in
production.

## When to use

- Adding/removing/renaming tables, columns, indexes, or constraints.
- Changing column types, nullability, defaults, or enum/check constraints.
- Backfilling or transforming existing rows.
- Reviewing an ORM migration or raw SQL migration before deploy.

For code review generally, use
`skills/engineering/code-review-checklist/SKILL.md`. For query/API contract
changes, use `skills/engineering/api-design-review/SKILL.md`.

## 1. Classify the change and its risk

| Change | Risk | Safe approach |
| --- | --- | --- |
| Add nullable column without default | Low | Direct DDL |
| Add column with constant default (modern Postgres/MySQL 8) | Low–Medium | Check engine/version behavior for table rewrite or metadata-only |
| Add NOT NULL / CHECK constraint on existing data | Medium | Validate existing data first; add constraint `NOT VALID`/`NOT ENFORCED` then validate (Postgres: `NOT VALID` + `VALIDATE CONSTRAINT`) |
| Add index | Medium–High | Create concurrently outside a transaction (`CREATE INDEX CONCURRENTLY` in Postgres; `ALGORITHM=INPLACE, LOCK=NONE` in MySQL where supported) |
| Drop column/table | High | Stop reading/writing first; keep a rollback window; contract in a later release |
| Rename column/table | High | Expand/contract with compatibility view or dual-write; avoid in-place rename if old app code still runs |
| Change column type | High | New column + dual-write/backfill + switch reads + drop old later |
| Rewrite/transform large data | High | Batched, throttled, idempotent, resumable backfill; monitor replication lag and locks |
| Add foreign key | Medium | Ensure indexes on referencing column; validate existing orphans; add not-valid then validate |

Know the database engine and version — locking behavior differs between
PostgreSQL, MySQL/MariaDB, SQLite, SQL Server, and cloud-managed variants.

## 2. Use expand → migrate → contract

1. **Expand (deploy A, backward-compatible):** add the new nullable column /
   new table / new index / dual-write path. Old and new app versions both work.
2. **Migrate (data):** backfill existing rows in batches; keep writes updating
   both old and new representations where needed; verify with counts/checksums.
3. **Switch (deploy B):** read from the new structure, keep writing both if a
   rollback window is needed. Monitor.
4. **Contract (deploy C, later):** stop writing/reading old structure; drop
   constraints, columns, or tables only after the rollback window passes.

Never combine an expand and a destructive contract in the same deploy.

## 3. Write the migration

- One logical change per migration file; forward migration + documented
  rollback plan (automatic down migrations are optional; a tested recovery SQL
  or backup restore is mandatory).
- DDL that acquires heavy locks: set lock timeouts (`lock_timeout`), retry
  with backoff on timeout instead of queueing behind a long transaction. On
  Postgres, avoid `ALTER TABLE` with a volatile default in an old version;
  add column, backfill, set default.
- **Indexes:** build concurrently and handle failure state (an invalid index
  left behind must be dropped and rebuilt). Verify the query planner uses it.
- **Constraints:** validate existing rows with a read query first; add
  constraint without long-held locks; validate separately. Consider NOT NULL via
  a CHECK constraint pattern on older Postgres.
- **Defaults:** distinguish DB default (for new rows) from backfilled values
  (for old rows); keep app-level defaults aligned.
- **Enums/types:** add values in separate migrations from usage (Postgres
  `ALTER TYPE ... ADD VALUE` limitations); avoid destructive renames.
- **IDs/sequences:** match types; avoid rewriting primary keys on large tables
  without a migration plan; use `bigint`/UUID strategy consistently.

## 4. Backfills

Write backfills as idempotent, resumable scripts/jobs, not one giant
transaction:

- Select a bounded batch (by primary key range or `updated_at`), update only
  rows that still need it, and loop with a small throttle.
- Safe under concurrent writes: use the new values only when not already set,
  or guard with version/timestamp conditions; re-run to fill gaps.
- Avoid long transactions, huge `IN (...)` lists, and table-wide locks.
- Monitor progress, errors, deadlocks, replication lag, and disk growth.
- Verify with validation queries before adding constraints or switching reads:
  - count of rows still missing new values;
  - duplicate/lost-row checks for moves between tables;
  - checksum/aggregate comparison old vs new;
  - orphan count before adding FKs.

## 5. Pre-deploy checklist

- [ ] Migration runs cleanly on a production-like copy with real data volume.
- [ ] Timing measured; lock level understood; timeouts set.
- [ ] Backup/PITR verified; recovery path documented.
- [ ] Migration is backward compatible with the currently deployed app version.
- [ ] App deploy order documented: migrate-then-app or app-then-migrate.
- [ ] Rollback plan: forward fix available, or restore, or app rollback safe.
- [ ] Long-running/backfill work is separated from the DDL deploy.
- [ ] Observability ready: logs, metrics, alerts for errors, locks, lag.

## 6. Post-deploy verification

- Run read-only validation queries: row counts, null/orphan checks, sample of
  transformed values.
- Confirm no sustained lock waits, replication lag, or error spikes.
- Verify the application reads/writes the new structure correctly.
- Do not drop old columns/tables until the agreed rollback window has passed
  and a final check confirms nothing references them.

## 7. Review format

When reviewing a migration, report:

1. **Verdict** — safe / safe with conditions / unsafe.
2. **Engine & lock risk** — what locks or rewrites occur, and how long on
   expected data volume.
3. **Compatibility** — behavior with old and new app code, deploy order.
4. **Findings** — blocking/should/nit with file/line, impact, and fix (safer
   DDL, batching, constraint rollout).
5. **Rollback plan** — gaps in recovery if the migration fails halfway.
6. **Validation queries** — queries to run before and after.

## Avoid

- Renaming columns/tables or dropping columns in one step while old code runs.
- Adding `NOT NULL` or unique constraints without checking/cleaning data.
- Building indexes non-concurrently on large production tables.
- Giant single-transaction backfills; unthrottled loops; unbounded memory use.
- Assuming the ORM generates safe DDL under locks — review the actual SQL.
- Running destructive migrations without a verified backup and rollback plan.

## Done when

- The migration uses expand/migrate/contract sequencing where needed.
- Lock behavior, batching, validation queries, and rollback/recovery are
  documented and tested on a production-like copy.
- Validation queries pass before constraints/read switches, and post-deploy
  checks confirm data integrity.
