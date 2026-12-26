# Core Backend Implementation Plan

Implementation is blocked until the user explicitly approves this specification.
After approval, work on `feature/phase-4-core-backend` and complete one numbered
task group at a time. Validate and commit each completed group before moving to
the next.

## 1. Add shared backend CRUD infrastructure

- Reuse `get_current_user` and database session setup.
- Add focused Pydantic schemas only for the resources covered by this phase.
- Add shared query or dependency helpers only if they reduce meaningful duplication.
- Keep route modules small and conventional.
- Validate ownership behavior in focused tests.

**Commit after validation:** shared Phase 4 dependencies and schema foundations pass
their focused tests.

## 2. Implement company CRUD

- Add `GET`, `POST`, `PUT`/`PATCH`, and `DELETE` routes for `/api/companies`.
- Enforce owned-company filtering and ownership checks.
- Return `404` for cross-user reads and mutations.
- Add focused success, validation, and authorization tests.

**Commit after validation:** company CRUD and ownership tests pass.

## 3. Implement application CRUD and filtering

- Add `GET`, `POST`, `PUT`/`PATCH`, and `DELETE` routes for `/api/applications`.
- Add optional company and status filters.
- Reuse the existing status default and fixed status lookup.
- Validate owned company references.
- Return `404` for cross-user reads and mutations.
- Add focused CRUD, filtering, status, and authorization tests.

**Commit after validation:** application CRUD and filtering tests pass.

## 4. Implement interview and deadline CRUD

- Add user-owned CRUD routes for `/api/interviews` and `/api/deadlines`.
- Validate that application identifiers belong to the authenticated user.
- Preserve existing database constraints.
- Return `404` for cross-user reads and mutations.
- Add focused CRUD and cross-user tests.

**Commit after validation:** interview and deadline ownership tests pass.

## 5. Implement skill CRUD and application-skill associations

- Add user-owned `/api/skills` CRUD routes.
- Add minimal association-management routes tied to owned applications and skills.
- Reject mismatched ownership and duplicate or invalid associations.
- Return `404` for cross-user resource access.
- Add focused success and authorization tests.

**Commit after validation:** skill and association tests pass.

## 6. Implement personal note CRUD

- Add user-owned CRUD routes for `/api/notes`.
- Validate that application identifiers belong to the authenticated user.
- Return `404` for cross-user reads and mutations.
- Add focused CRUD and cross-user tests.

**Commit after validation:** personal note CRUD and ownership tests pass.

## 7. Add authenticated read-only status lookup

- Add authenticated `GET /api/statuses`.
- Return the existing fixed statuses in display order.
- Do not add status mutation routes.
- Add focused authenticated lookup tests.

**Commit after validation:** fixed status lookup tests pass.

## 8. Add final Phase 4 backend validation

- Run migration checks only if schema changes are approved and required.
- Run focused Phase 4 tests, then the complete backend suite.
- Review the diff for cross-user access, secret exposure, and out-of-scope behavior.
- Document local API setup only if implementation introduces required configuration.

**Commit after validation:** only if a final correction is needed; do not combine
unrelated changes into a task-group commit.
