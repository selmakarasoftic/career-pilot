# Authentication Validation

No validation item is considered passed until it is run and reviewed. The Phase 3
implementation is ready for approval only after all applicable items below pass.

## Migration and Password Validation

Run migration checks from `backend/` using the dedicated `careerpilot_test` database:

```powershell
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
.\.venv\Scripts\python.exe -m alembic -x target=test downgrade -1
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
```

Expected results:

- The `users.password_hash` migration applies cleanly to `careerpilot_test`.
- `downgrade -1` reverses only the newest authentication migration.
- A subsequent upgrade restores password-hash support.
- Existing Phase 2 seed users remain present and valid after upgrade and downgrade.
- Passwords are stored only as secure hashes.
- Plaintext password values do not appear in database rows or API responses.

## Backend Authentication Tests

Run the focused authentication tests and then the complete backend suite:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_auth.py
.\.venv\Scripts\python.exe -m pytest
```

Do not duplicate tests already implemented in earlier task groups. Add only new behavior
covered by the authentication task currently being implemented.

Expected results:

- Registration creates a user and returns an access token plus public identity fields.
- Registration rejects a password shorter than 8 characters.
- Registration rejects duplicate and malformed emails.
- Login succeeds with valid credentials.
- Login rejects invalid email/password combinations without identifying which credential
  was incorrect.
- Password storage contains a hash, not plaintext.
- The JWT contains the authenticated user's identity and expires.
- `POST /api/auth/logout` succeeds for an authenticated request.
- Logout has no server-side revocation behavior in this phase.

## Protected Endpoint Tests

Expected results:

- `GET /api/auth/me` succeeds with a valid unexpired bearer token.
- `GET /api/auth/me` returns `401` with no token.
- `GET /api/auth/me` returns `401` with malformed or invalid tokens.
- `GET /api/auth/me` returns `401` with an expired token.
- User A's token returns user A's identity and cannot select user B's identity.
- No account endpoint accepts a password or password-hash field.
- The authentication dependency rejects a validly signed token for a deleted or
  nonexistent user.

## Frontend Validation

Start the frontend and backend locally, then verify:

- Registration displays validation and API errors and creates a usable logged-in state.
- Login displays loading and API errors and stores the access token securely in the
  approved frontend state.
- An unauthenticated request to the placeholder dashboard redirects to login.
- The placeholder dashboard is visible only while authenticated.
- Logout clears frontend authentication state and redirects to login.
- Registration and login API calls exist only in `frontend/src/services/api.js`.
- Loading and error states are visible for auth actions.

## Public Health Validation

Verify `GET /health` remains public and unchanged:

```text
GET /health
200 {"status":"ok"}
```

The health endpoint must not require a token.

## Scope and Safety Review

Confirm Phase 3 has not implemented:

- Refresh tokens or server-side session/token revocation.
- Email verification or password reset.
- Account deletion or password change.
- Name, role, OAuth, MFA, or profile features.
- Company, application, interview, deadline, skill, association, note, CRUD, search, or
  dashboard business functionality.
- n8n, MCP, RAG, deployment, Terraform, or CI/CD behavior.
- Real JWT secrets, database credentials, passwords, or actual `.env` files.

Confirm every implementation commit remains on
`feature/phase-3-authentication`, no push or pull request is created, and the full
diff contains no secrets or out-of-scope implementation.

## Merge Readiness

Phase 3 is ready for the user's manual pull request process only after registration,
login, logout, password hashing, JWT behavior, protected endpoint behavior, frontend
route guarding, and the full backend suite pass their focused checks. The roadmap phase
is not complete until the user confirms that validation succeeds and the pull request
has been merged.
