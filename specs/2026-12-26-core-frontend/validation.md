# Core Frontend Validation

**Status: Phase 5 validation passed; implementation was merged in PR #11 on 2026-12-26.
Both GitHub Actions jobs passed.**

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

## Task Group 4 Validation Record — 2026-12-26

### Automated

- `frontend`: `npm ci` — passed.
- `frontend`: `npm run build` — passed after the visual polish.
- `backend`: `.\.venv\Scripts\python.exe -m pytest` — 82 passed, 5 deprecation warnings.
- `git diff --check` — passed.
- CI review: the existing backend job is unchanged. The frontend build job is pending
  Task Group 5 and was not started as part of Task Group 4.

### Manual

The user confirmed the browser validation passed, including authentication and session
handling, dashboard data, CRUD and filtering workflows, application-related resources,
visible errors and empty states, and responsive review at 320 CSS pixels and desktop.

## Task Group 5 Validation Record — 2026-12-26

- `frontend`: `npm ci` — passed locally.
- `frontend`: `npm run build` — passed locally.
- Workflow diff review confirmed the existing backend job is unchanged and the separate
  frontend job runs both required commands.
- `actionlint` was unavailable locally; GitHub Actions validated both jobs on PR #11.

## Completion

Phase 5 validation succeeds when the existing backend suite and frontend build pass, the
pull-request workflow runs both checks without changing the backend job, and the
functional and responsive acceptance checks pass. These criteria passed, and the pull
request was merged. Phase 5 is complete.
