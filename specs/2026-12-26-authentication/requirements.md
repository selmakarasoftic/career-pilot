# Authentication Requirements

## Phase and Approval Status

- Phase: 3 — Authentication
- Specification status: Approved; implementation approved.
- Approved branch: `feature/phase-3-authentication`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Add minimal user registration, login, logout, password hashing, and authenticated access
for CareerPilot. Phase 3 establishes the identity boundary used by later application
CRUD features without implementing those CRUD features.

## Approved Design Decisions

- Use JWT bearer tokens for authentication.
- Registration requires email and password only.
- Passwords require at least 8 characters.
- Logout is stateless: the backend confirms the request and the frontend removes the
  stored token. The phase does not implement refresh tokens or server-side token
  revocation.
- Keep `GET /health` public.
- Provide public registration and login pages.
- Provide a minimal auth-protected placeholder dashboard page.
- Protect the authenticated backend account endpoint.
- All API calls from the React frontend remain centralized in
  `src/services/api.js`.

## Functional Requirements

1. A new account is created through `POST /api/auth/register`.
2. Registration accepts an email and password and returns the created user's public
   identity fields and an access token.
3. Email addresses are unique, normalized consistently, and rejected when already
   registered.
4. Invalid or malformed registration input uses FastAPI/Pydantic validation behavior.
5. Passwords must contain at least 8 characters.
6. Passwords are stored only as secure Argon2 or bcrypt password hashes. Plaintext
   passwords must never be persisted or returned by API responses.
7. A user logs in through `POST /api/auth/login` using email and password.
8. Successful login returns an access token and the authenticated user's public identity
   fields.
9. Invalid email or password produces a non-successful authentication response that
   does not reveal which credential was incorrect.
10. JWT tokens identify a user and expire; the access token is sent as
    `Authorization: Bearer <token>`.
11. The backend provides `GET /api/auth/me` as a protected endpoint. It returns only the
    identity of the user represented by the valid token.
12. Requests to `GET /api/auth/me` without a valid token return `401 Unauthorized`.
13. Logout is available through `POST /api/auth/logout`. It succeeds for an authenticated
    request and does not expose or return credentials.
14. A stateless logout does not provide server-side revocation; its security guarantee is
    limited to removing the token from the frontend. No refresh-token behavior is added.
15. The React login and registration screens show loading and user-visible error states.
16. The frontend stores only the access token and minimal authenticated-user state needed
    for route guarding and logout.
17. Unauthenticated frontend access to the placeholder dashboard redirects to login.
18. The authenticated placeholder dashboard must show enough information to prove that
    the protected route is working, while adding no application CRUD functionality.
19. Logout removes authenticated frontend state and redirects to login.
20. CORS remains configured for the local React frontend.

## Password and Secret Handling

21. Password hashing uses an appropriate password-hashing library.
22. JWT signing configuration is read from environment variables.
23. `.env.example` may contain placeholder names and non-secret example values only.
24. Real JWT secrets, database credentials, or passwords must never be committed,
    printed in logs or output, or placed in tracked documentation.
25. API responses must not include password or password-hash fields.

## Authorization and Isolation

26. The current authenticated user is derived from the validated JWT, not from a client-
    supplied user identifier.
27. `/api/auth/me` must never accept or use a target user ID that can select another
    user's identity.
28. The authentication dependency must be reusable for later protected endpoints and
    must require a valid, non-expired token.
29. Every user-owned operation implemented outside this phase must continue to verify
    ownership. Phase 3 adds no company, application, interview, skill, deadline, or
    note CRUD operation.
30. Cross-user auth tests must prove that valid tokens do not allow user A to retrieve or
    alter user B's account identity through the account endpoint.

## Out of Scope

- Email verification and password-reset flows.
- Name or profile fields beyond the existing `users` email identity.
- Refresh tokens, remember-me, OAuth, MFA, passkeys, and social login.
- Server-side session storage or token revocation.
- Account deletion or password changes.
- User roles or administrator accounts.
- Company, application, interview, deadline, skill, status, association, note, dashboard,
  search, or CRUD functionality.
- n8n, MCP, RAG, deployment, Terraform, CI/CD, or production infrastructure.

## Dependencies

- Approved constitution: `specs/mission.md`, `specs/tech-stack.md`, and
  `specs/roadmap.md`.
- Completed Phase 1 repository skeleton.
- Completed Phase 2 database schema.
- Explicit user approval of this specification before implementation.
