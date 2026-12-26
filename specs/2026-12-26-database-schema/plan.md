# Database Schema Implementation Plan

Implementation is blocked until the user explicitly approves this specification.
After approval, work on `feature/phase-2-database-schema` and complete one numbered
task group at a time. Validate and commit each completed group before moving to the
next.

## 1. Establish database model conventions

- Extend the existing SQLAlchemy database configuration without changing the public
  `/health` behavior.
- Define the ownership root and relational models for users, companies, applications,
  application statuses, interviews, deadlines, skills, application-skill associations,
  and personal notes.
- Add ownership-aware foreign keys, unique constraints, checks, and indexes needed to
  prevent cross-user associations and orphaned records.
- Keep password fields and authentication behavior out of this phase.
- Add pre-migration checks that import the model metadata and configure/map the SQLAlchemy
  models. These checks must not create database tables or use `metadata.create_all`.

**Commit after validation:** model metadata loads and focused metadata/mapping checks
pass without requiring Alembic migrations or creating tables.

## 2. Add Alembic and versioned schema migrations

- Add Alembic to the backend dependency manifest and configure it against the existing
  database settings and SQLAlchemy metadata.
- Create reviewed migrations for the complete schema, indexes, constraints, reminder
  view, and fixed status lookup records. The reminder view is created in a versioned
  Alembic migration in this task group.
- Set and test the persisted default application status as `Saved`.
- Include downgrade operations and avoid using `metadata.create_all` for schema setup.
- Configure a dedicated test database named `careerpilot_test`; require explicit
  test-database configuration and fail closed before destructive operations unless the
  connected database name is exactly `careerpilot_test`. Never fall back to
  `DATABASE_URL` for destructive validation.
- Add PostgreSQL-backed schema, constraint, and migration tests now that migrations are
  available.

**Commit after validation:** an empty PostgreSQL 17 test database upgrades to the latest
migration and the documented downgrade path succeeds. Schema and constraint tests pass
against `careerpilot_test`; safety checks reject `careerpilot` and unrelated database
names before making changes.

## 3. Add restricted interview reminder access

- Provision the dedicated n8n PostgreSQL login only after Task Group 2 has migrated the
  reminder view.
- Grant only the necessary database `CONNECT`, schema `USAGE`, and `SELECT` on the
  reminder view. Ensure the login has no effective direct table access, write
  privileges, schema creation privileges, or role-management privileges through direct
  grants, `PUBLIC`, or inherited memberships.
- Keep role provisioning separate from the Alembic migration and require
  database-administrator privileges only where needed. Supply the login secret
  out-of-band; do not commit, log, display, or request real credentials in the AI
  conversation.
- Add PostgreSQL tests proving the role can read the view but cannot read underlying
  tables or perform writes or schema/role changes.

**Commit after validation:** the view returns only eligible reminder rows and the
dedicated role's effective privileges are limited as specified.

## 4. Add repeatable development seed data

- Add a separate command for synthetic sample users and related company, application,
  interview, deadline, skill, association, and note records.
- Make repeated runs idempotent and keep credentials and real personal data out of
  fixtures and documentation.
- Keep the fixed status reference rows owned by the migration rather than duplicating
  them in the sample-data command.

**Commit after validation:** running the seed command more than once leaves one
consistent set of sample records and preserves valid relationships.

## 5. Add focused database tests and documentation

- Add PostgreSQL-backed tests for migrations, seeded statuses, sample seed behavior,
  persistence, one-to-many and many-to-many relationships, constraints, and
  cross-user reference rejection.
- Test reminder view filtering, field scope, and read-only privileges.
- Require a dedicated disposable `careerpilot_test` database for PostgreSQL-backed
  checks. Test configuration must select it explicitly and must never silently use
  `DATABASE_URL`.
- Test that destructive migration, downgrade, and reset operations abort before any
  change when configured for `careerpilot` or any other database name.
- Update the README and repository setup guidance with actual migration, seed, and
  database-test commands after they exist.
- Keep documented setup limited to local placeholders; never commit or log real
  credentials, or request them in the AI conversation.

**Commit after validation:** all focused database tests pass and the documented commands
match the implemented project.

## 6. Final Phase 2 validation

- Apply and, where needed, downgrade or reset migrations only against the explicitly
  configured disposable `careerpilot_test` database. Verify the resolved database name
  before any destructive operation.
- Run migration, seed, model, and database integration tests against PostgreSQL 17.
- Verify same-user relationship constraints and the n8n role's effective privileges.
- Run the complete backend Pytest suite and review the final diff for scope, secrets,
  and accidental application/API/authentication work.
- Confirm the approved phase requirements are satisfied before handing off for the
  user's manual pull request process.

**Commit after validation:** only if a final correction is needed; do not combine
unrelated changes into a task-group commit.

