# Backend CI Requirements

## Approval Status

- Status: Approved by the user on 2026-12-26.
- Branch: `fix/backend-ci`
- Scope: Pull-request CI for the existing backend only.

## Context and Objective

Phases 1 through 4 were validated locally before CI was introduced. This work runs their
existing backend tests in CI and enables automated checks on subsequent pull requests.

Run all existing backend tests on every pull request using PostgreSQL and the existing
`careerpilot_test` database protections.

## Requirements

1. A GitHub Actions workflow runs for every pull request.
2. The job provides PostgreSQL 17 and a disposable database named `careerpilot_test`.
3. The job installs dependencies from `backend/requirements.txt`; no dependencies are
   added or replaced.
4. The job sets `TEST_DATABASE_URL` to the test database and uses the existing Alembic
   test target and seed command to prepare it.
5. The job runs the complete existing backend test suite from `backend/` with
   `python -m pytest`, without selecting or excluding tests.
6. Setup or test failures fail the pull-request check.
7. CI uses only disposable service credentials and introduces no real secrets.

## Out of Scope

- Reopening or changing completed work from Phases 1 through 4.
- Changing, adding, or removing backend tests.
- Changing application code, dependencies, or the existing test database safeguards.
- Frontend checks, deployments, Terraform, or CI behavior beyond pull-request backend
  tests.
