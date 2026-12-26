# Core Frontend Validation

**Status: Specification approved by the user on 2026-12-26; implementation and validation
not started.**

## Automated Checks

- From `frontend/`, run `npm ci`.
- From `frontend/`, run `npm run build`.
- From `backend/`, run the existing complete backend suite with `python -m pytest`.
- Confirm the pull-request workflow preserves the existing backend job and adds a
  frontend job that runs `npm ci` and `npm run build`.

## Functional Acceptance

- Register, log in, reload an authenticated page, and log out using existing endpoints.
- Confirm unauthenticated access redirects to login and an invalid/expired token clears
  the local authenticated state.
- Confirm the dashboard displays status counts and up to five upcoming interviews and
  deadlines using existing API responses.
- Create, read, update, and delete applications and companies.
- Search applications by job title and company name; filter by company and status.
- Create, read, update, and delete interviews, deadlines, notes, and skills.
- Add and remove an application-skill association.
- Confirm API errors and validation failures are visible and loading/empty states are
  usable.
- Confirm no backend changes or new frontend dependencies are needed.

## Responsive Acceptance

- Review login, registration, dashboard, lists, and forms at a narrow mobile viewport
  (320 CSS pixels) and a desktop viewport.
- Confirm content remains readable and controls remain reachable without horizontal
  overflow.

## Completion

Phase 5 validation succeeds when the existing backend suite and frontend build pass, the
pull-request workflow runs both checks without changing the backend job, and the
functional and responsive acceptance checks pass. The roadmap phase remains incomplete
until the user confirms the pull request has been merged.
