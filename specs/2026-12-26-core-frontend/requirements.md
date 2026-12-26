# Core Frontend Requirements

## Phase and Approval Status

- Phase: 5 — Core Frontend
- Specification status: Approved by the user on 2026-12-26; implementation and validation
  completed and merged in PR #11.
- Branch: `feature/phase-5-core-frontend`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Deliver a minimal, responsive React frontend for the existing CareerPilot API. Reuse the
current authentication implementation and backend resource endpoints without backend
changes or dependencies beyond the existing frontend stack.

## Approved Design Decisions

- Reuse the existing JWT registration, login, current-user, and logout endpoints, token
  storage, and protected dashboard behavior.
- Use React, Vite, and the existing Zustand dependency.
- Keep every HTTP request in `src/services/api.js`; components and stores do not call
  `fetch` directly.
- Provide application-status counts and up to five upcoming interviews and five upcoming
  deadlines on the dashboard. Derive these from existing endpoints; do not add an
  aggregate endpoint.
- Provide application keyword search over job title and company name. Use existing
  backend filters for company and status.
- Give companies and skills simple management lists. Manage interviews, deadlines, notes,
  and application-skill associations from the relevant application view.
- Keep the interface clean, consistent, responsive, and minimal, with mobile-first
  layouts, visible loading feedback, and user-facing errors.
- Add a separate frontend build job to the existing pull-request CI workflow; preserve
  the existing backend job and its behavior.

## Functional Requirements

1. Existing users can register, log in, and log out using the current API contract.
2. A valid authenticated session can access the protected application interface.
   Unauthenticated users are directed to login, and an invalid/expired token is cleared.
3. The authenticated user can view their application dashboard, with counts for the
   existing application statuses and up to five upcoming interviews and deadlines.
   Dashboard data comes from existing authenticated endpoints.
4. Users can list, create, view, update, and delete their applications and companies
   through the existing API.
5. Users can search applications by job title or associated company name and filter
   applications by company and status using the existing backend filters.
6. Users can list, create, update, and delete interviews, deadlines, personal notes, and
   skills using the existing API.
7. Users can associate and disassociate their skills with an application through the
   existing application-skill endpoints.
8. Application status definitions remain read-only and are loaded from the existing
   status endpoint. The existing status values and `Saved` default are preserved.
9. Forms and lists expose loading, empty, success where appropriate, and user-visible
   error states. API validation and authorization errors are not silently discarded.
10. Layouts and controls remain usable on narrow mobile viewports and adapt to larger
    screens.
11. Shared frontend state uses Zustand where needed; existing auth state and token
    handling are reused rather than replaced.
12. The existing pull-request workflow continues to run its backend tests unchanged and
    additionally runs `npm ci` followed by `npm run build` in `frontend/`.

## Constraints

- No backend code, API contracts, database schema, or backend dependencies change.
- Do not add frontend dependencies, routing frameworks, charting, or a new frontend test
  framework for this phase.
- Do not add functionality from later phases, including n8n, MCP, RAG, deployment, or
  Terraform.
- Do not refactor unrelated backend, CI, or skeleton behavior.

## Dependencies

- Approved constitution: `specs/mission.md`, `specs/tech-stack.md`, and
  `specs/roadmap.md`.
- Existing Phase 3 authentication and Phase 4 resource APIs.
- Backend CI prerequisite, validated and merged.
- Explicit user approval of this specification before implementation.
