# Authentication Implementation Plan

Implementation is blocked until the user explicitly approves this specification.
After approval, work on `feature/phase-3-authentication` and complete one numbered
task group at a time. Validate and commit each completed group before moving to the
next.

## 1. Add authentication configuration and password support

- Extend the existing backend configuration with environment variables for JWT signing
  and access-token lifetime.
- Add the approved password-hashing and JWT dependencies to the backend manifest.
- Add focused configuration and password utility tests.
- Keep real secrets out of source control and track placeholders only in
  `.env.example`.

**Commit after validation:** authentication configuration and password/JWT utilities
pass their focused tests.

## 2. Extend the users migration and persistence model

- Add a migration for the `users.password_hash` field needed by authentication.
- Update the SQLAlchemy user model without changing the Phase 2 schema relationships or
  status ownership design.
- Ensure the migration and downgrade preserve existing Phase 2 seed users.
- Ensure password hashes are never exposed in Pydantic response models or API data.
- Add migration and persistence tests using the dedicated `careerpilot_test` database.

**Commit after validation:** the migration upgrades and downgrades in the test database,
and password hash persistence is verified without plaintext storage.

## 3. Implement registration and login

- Add Pydantic request and public-response schemas for registration and login.
- Implement `POST /api/auth/register` and `POST /api/auth/login`.
- Normalize and validate email input, enforce the 8-character minimum, hash passwords,
  and reject duplicate emails.
- Return JWT access tokens without returning password or password-hash fields.
- Add focused API tests for success, duplicate email, invalid password, and validation
  behavior.

**Commit after validation:** registration and login tests pass and API responses contain
no password data.

## 4. Implement the protected account endpoint and logout

- Add a reusable JWT authentication dependency.
- Implement `GET /api/auth/me` and `POST /api/auth/logout`.
- Derive the current user only from the validated token.
- Keep `/health` public and ensure missing or invalid tokens return `401`.
- Implement logout as a successful stateless confirmation; do not add token revocation.
- Add tests for missing, invalid, expired, and valid tokens.

**Commit after validation:** protected endpoint and logout tests pass, including cross-
user identity isolation for the account endpoint.

## 5. Implement minimal frontend authentication

- Add login and registration screens and a minimal auth-protected placeholder dashboard.
- Add a central Zustand authentication store if needed for route state.
- Keep every frontend HTTP call in `frontend/src/services/api.js`.
- Store only the access token and minimal user state.
- Add unauthenticated route redirects and logout behavior.
- Add loading and user-visible error states.
- Keep no application CRUD UI in this phase.

**Commit after validation:** frontend registration, login, protected-route redirect,
and logout flows work locally without out-of-scope screens.

## 6. Add authentication tests and documentation

- Add backend tests for registration, login, logout, password hashing, protected
  endpoints, invalid/expired tokens, and cross-user identity isolation.
- Add the minimal authentication setup and environment placeholders to the README.
- Confirm `/health` remains public and unchanged.
- Review the diff for secrets, plaintext passwords, and out-of-scope functionality.
- Run the complete backend Pytest suite.

**Commit after validation:** only if a final correction is needed; do not combine
unrelated changes into a task-group commit.

## 7. Final Phase 3 validation

- Run migrations and backend tests against the dedicated PostgreSQL test database.
- Verify frontend registration, login, protected placeholder route, and logout locally.
- Confirm `GET /health` remains public and successful.
- Confirm no refresh, sessions, CRUD, or future integration behavior was added.
- Confirm approved requirements are satisfied before handing off for the user's manual
  pull request process.
