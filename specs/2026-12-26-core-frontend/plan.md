# Core Frontend Plan

The Phase 5 specification was approved by the user on 2026-12-26. Task Groups 1–5 were
implemented and validated on `feature/phase-5-core-frontend`, then merged in PR #11.
Both GitHub Actions jobs passed. Changes remained within the approved frontend and
additive CI scope.

## 1. Extend the API service and authenticated application shell

- Add centralized API methods for existing application, company, status, interview,
  deadline, skill, note, and application-skill endpoints.
- Keep request headers, base URL, response parsing, and API errors centralized in
  `src/services/api.js`.
- Reuse the existing auth store, login/register flow, and protected route behavior.
- Add only the Zustand state needed for frontend resource data and request status.

**Completion:** Components and stores use the API service; existing auth behavior remains
intact.

## 2. Build the dashboard and application workflow

- Add minimal responsive navigation and authenticated dashboard views.
- Derive status counts and the next five upcoming interviews and deadlines from existing
  API responses.
- Implement application list, create, view, edit, and delete behavior.
- Add keyword search over job title and company name, plus existing company and status
  filters.

**Completion:** An authenticated user can review the summary and manage/search/filter
their own applications using current endpoints.

## 3. Add company and application-related resource management

- Implement company and skill list/create/edit/delete views.
- Add interview, deadline, and note management within an application view.
- Add and remove skill associations for an application.
- Use only existing backend routes and fields; show loading, empty, and error states.

**Completion:** In-scope resources are usable from the selected contextual UI without
backend changes.

## 4. Apply responsive styling and validate frontend workflows

- Style the interface mobile-first and keep shared visual patterns consistent.
- Exercise authentication, CRUD, filters, dashboard loading, and API error handling
  against the existing backend.
- Keep dependencies unchanged and do not add a frontend test framework.

**Completion:** The Phase 5 acceptance criteria and responsive checks pass.

## 5. Extend pull-request CI with a frontend build check

- Preserve the existing backend test job and its commands.
- Add a separate job using Node.js to run `npm ci` and `npm run build` from `frontend/`.
- Keep the workflow limited to pull-request validation; add no deployment behavior.

**Completion:** Pull requests continue to run backend tests and also require the frontend
build to succeed.
