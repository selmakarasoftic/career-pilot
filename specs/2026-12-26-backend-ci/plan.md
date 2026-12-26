# Backend CI Plan

The user approved this specification on 2026-12-26. Work on `fix/backend-ci` and keep the
change limited to backend pull-request testing.

Phases 1 through 4 were validated locally. This task runs those existing tests in CI; it
does not reopen or change those phases.

## 1. Add the pull-request workflow

- Add one GitHub Actions workflow that runs on pull requests.
- Provide a PostgreSQL 17 service and a disposable `careerpilot_test` database.
- Install `backend/requirements.txt`.
- Set `TEST_DATABASE_URL`, apply migrations with the existing test target, and run the
  existing test seed command.
- Run the full suite with `python -m pytest` from `backend/`.
- Do not modify tests, dependencies, application code, or deployment configuration.

**Completion:** The workflow runs all existing backend tests and reports failures as a
failed pull-request check.

## 2. Validate

- Review the workflow triggers, database target, and commands against the existing backend
  test setup.
- Run the documented backend test command against `careerpilot_test` where local
  PostgreSQL is available.
- Confirm the pull-request workflow completes successfully before treating the CI work as
  validated.
