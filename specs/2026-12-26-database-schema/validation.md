# Database Schema Validation

No validation item is considered passed until it has been run and its result reviewed.
Run PostgreSQL-backed checks only against the dedicated disposable PostgreSQL 17
database named `careerpilot_test`, selected through explicit test-database configuration.
The test suite must not fall back to the application's `DATABASE_URL`.

## Migration Validation

After implementation adds the Alembic configuration and explicitly selects
`careerpilot_test`, run from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
.\.venv\Scripts\python.exe -m alembic -x target=test downgrade base
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
```

Expected results:

- All migrations apply to an empty `careerpilot_test` database.
- The documented downgrade path returns the test schema to its initial state.
- A subsequent upgrade restores the full schema.
- The application does not rely on `metadata.create_all` to create or update schema.
- The reminder view is created by a versioned Alembic migration.
- The connection target is verified as `careerpilot_test` before downgrade or any
  destructive reset; the operation fails before changes for `careerpilot` and every
  unrelated database name.

Provision `careerpilot_test` separately. Do not let tests or migration helpers create or
drop databases implicitly. Never run destructive validation against the main
`careerpilot` database or an unrelated database.

## Schema and Relationship Tests

Run the focused database tests and then the full backend suite from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Expected results:

- The schema contains at least five application-owned tables, including `users`.
- Required one-to-many and many-to-many relationships are present.
- Users, companies, applications, interviews, deadlines, skills, skill associations,
  and personal notes persist and reload correctly.
- A user-owned record cannot reference another user's company, application, or skill
  through database relationships.
- Unique constraints, foreign keys, and other declared integrity constraints reject
  invalid or duplicate relationships.
- New persisted applications use the `Saved` status.
- Database persistence survives a new session/connection.
- PostgreSQL-backed schema and constraint tests run only after Alembic migrations are
  available and run only against `careerpilot_test`.

Before Alembic migrations exist, model metadata import and SQLAlchemy mapping checks
may run independently. They must not create tables or use `metadata.create_all`.

## Test Database Safety

Expected results:

- Test database configuration explicitly identifies the database `careerpilot_test`.
- The test suite does not silently reuse `DATABASE_URL` when test database configuration
  is missing.
- Migration, downgrade, and reset safety checks resolve the connected database name
  before making changes and abort before DDL or data changes unless it is exactly
  `careerpilot_test`.
- Tests using configurations naming `careerpilot` or any unrelated database prove that
  destructive operations are rejected without making changes.
- No test command drops or modifies the main `careerpilot` database or any unrelated
  database.

## Status and Seed Validation

Expected results:

- The six approved application statuses exist exactly once with the approved display
  labels.
- Status records are established by migrations and remain available after a fresh
  upgrade.
- The synthetic development seed command completes successfully and can be run more
  than once without duplicating or corrupting records.
- No seed fixture or command requires real credentials or personal information.

## Reminder View and Privilege Validation

The reminder view is created by the versioned Alembic migration. Provision the
dedicated reminder login separately after that migration, then validate using
PostgreSQL 17:

- Verify the view returns only future, scheduled interviews.
- Verify each row contains only approved reminder fields, including recipient email and
  interview/application context.
- Verify past or non-scheduled interviews are omitted.
- Verify personal notes, password data, and unrelated tables are not exposed.
- Verify the dedicated login can `SELECT` from the reminder view.
- Verify its effective privileges are limited to database `CONNECT`, schema `USAGE`,
  and `SELECT` on the reminder view.
- Verify it cannot directly read underlying tables or perform `INSERT`, `UPDATE`,
  `DELETE`, schema creation, or role changes, including through `PUBLIC` grants or
  inherited role memberships.
- Verify real credentials are supplied out-of-band and are never committed, displayed
  in logs or command output, or requested or pasted in the AI conversation.

The centralized reminder view may include eligible rows for multiple users. Application
API isolation remains a separate requirement and must not be weakened by this view.

## Scope and Safety Review

Confirm Phase 2 has not implemented:

- Authentication, password hashing, or API authorization.
- CRUD API routes or React application functionality.
- The n8n workflow or reminder delivery behavior.
- MCP, RAG, deployment, Terraform, or CI/CD.
- Actual `.env` files, passwords, database credentials, or tokens.

Confirm tests and destructive database operations target only the explicitly configured
disposable `careerpilot_test` database. Do not drop or modify the main `careerpilot`
database or unrelated databases.

## Merge Readiness

The Phase 2 implementation is ready for the user's manual pull request process only
when migrations, seed data, relationships, persistence, ownership constraints, and
read-only reminder access all pass their required checks; the full backend Pytest suite
passes; documentation matches the actual commands; and the final diff contains no
secrets or out-of-scope implementation. The roadmap phase is not complete until
validation succeeds and the user confirms the pull request has been merged.

