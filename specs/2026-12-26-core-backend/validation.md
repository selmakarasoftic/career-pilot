# Core Backend Validation

No validation item is considered passed until it is run and reviewed.

## Database Validation

The Phase 2 migration and seed state must remain compatible.

Run migration checks only if approved schema changes are introduced during
implementation. From `backend/` using `careerpilot_test`, use:

```powershell
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
.\.venv\Scripts\python.exe -m alembic -x target=test downgrade -1
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
```

Only run downgrade or migrations against `careerpilot_test`. Do not alter the
application database or downgrade the database schema without an approved migration
task.

Expected results:

- If no schema changes are introduced, existing migrations remain applicable.
- If a schema change is approved, the new migration applies cleanly and downgrades only
  its newest revision.
- Existing seed users and statuses remain intact.
- `GET /health` remains public and unchanged.

## Authentication and Ownership Tests

Expected results:

- Every resource endpoint rejects missing or invalid bearer tokens with `401`.
- `GET /api/statuses` rejects missing or invalid bearer tokens with `401`.
- Valid tokens derive the owner internally and cannot select another user's identity.
- Cross-user reads, updates, and deletes consistently return `404`.
- Deleted or nonexistent token subjects remain rejected.

## Company CRUD Tests

Verify:

- Authenticated create, list/detail, update, and delete behavior.
- User isolation for every operation.
- Validation for required and malformed fields.
- Duplicate owned company names remain rejected by existing constraints.

## Application CRUD and Filtering Tests

Verify:

- Authenticated create defaults status to `Saved` when omitted.
- Status codes must reference an existing fixed status.
- Owned company identifiers are required and validated.
- List/detail/update/delete behavior is isolated by owner.
- Cross-user access consistently returns `404`.
- Company and status filters return only matching owned applications.

## Interview and Deadline CRUD Tests

Verify:

- User-owned create, list/detail, update, and delete behavior.
- Application references belong to the authenticated user.
- Existing database constraints remain enforced.
- Cross-user access consistently returns `404`.

## Skill and Association Tests

Verify:

- User-owned skill CRUD behavior.
- Association creation is restricted to an owned application and owned skill.
- Duplicate, mismatched, and invalid associations are rejected.
- Association deletion does not affect records owned by another user.
- Cross-user resource access consistently returns `404`.

## Personal Note CRUD Tests

Verify:

- User-owned create, list/detail, update, and delete behavior.
- Application references belong to the authenticated user.
- Cross-user access consistently returns `404`.

## Status Lookup Tests

Verify:

- Missing or invalid bearer tokens receive `401`.
- Authenticated `GET /api/statuses` returns fixed statuses in display order.
- There are no status create, update, or delete routes.
- Status data is not mutable through the Core Backend API.

## API Safety and Documentation

Verify:

- API responses contain no password or password-hash fields.
- Validation errors do not expose submitted password values or hash fields.
- No real `.env` files or secrets are tracked.
- `/health` remains public.
- No out-of-scope frontend, n8n, MCP, RAG, Terraform, or CI/CD behavior is added.

## Final Test Commands

Run focused tests by node ID or focused test modules during implementation.
Run the complete suite after final implementation:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest
```
