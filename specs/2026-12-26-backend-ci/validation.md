# Backend CI Validation

Phases 1 through 4 were validated locally before this CI workflow. This validation checks
that their existing backend tests also run in CI and that subsequent pull requests receive
an automated check.

## Workflow Checks

- Every pull request starts the backend CI workflow.
- The PostgreSQL 17 service is healthy and the configured URL targets only
  `careerpilot_test`.
- Existing migrations and seed setup complete successfully.
- `python -m pytest` runs from `backend/` without test selection or exclusions.
- All existing backend tests pass; any setup or test failure fails the check.

## Scope and Safety Checks

- No backend tests, application code, dependency manifests, or unrelated files change.
- No production database, external credentials, deployment, or Terraform are used.
- The workflow uses the existing test database safeguards and disposable CI data.
