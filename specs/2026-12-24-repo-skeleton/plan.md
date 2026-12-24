# Repository Skeleton Implementation Plan

Implementation starts only after this specification is reviewed and explicitly approved.
The implementation will use `feature/phase-1-repo-skeleton` and will proceed one task
group at a time.

## 1. Establish the backend skeleton

- Create the minimal Python and FastAPI project structure.
- Add backend dependency configuration.
- Create the FastAPI application entry point.
- Do not implement `GET /health` in this task group.

**Commit after validation:** backend skeleton can start successfully and contains no
health endpoint yet.

## 2. Prepare environment configuration

- Create `backend/.env.example` and `frontend/.env.example`.
- Use only local placeholder values.
- Configure environment loading for `DATABASE_URL` and `CORS_ORIGINS`.
- Configure `VITE_API_BASE_URL`.
- Ensure actual `.env` files are ignored by Git.
- Confirm both example files are tracked.

**Commit after validation:** environment configuration and ignore behavior meet the
requirements before PostgreSQL connectivity validation begins.

## 3. Add minimal PostgreSQL configuration

- Add minimal SQLAlchemy configuration driven by `DATABASE_URL`.
- Document PostgreSQL 17 local setup.
- Verify local database connectivity independently.
- Do not create models or schema objects.

**Commit after validation:** SQLAlchemy configuration loads and local connectivity is
verified without database schema changes.

## 4. Add the public health endpoint and backend test

- Implement `GET /health`.
- Verify HTTP 200 and exact JSON body `{"status":"ok"}`.
- Add the initial Pytest test.
- Configure CORS for the local frontend origin.
- Test backend independence from PostgreSQL by temporarily using an unreachable
  `DATABASE_URL`; do not stop or modify the actual PostgreSQL service.

**Commit after validation:** `python -m pytest` passes and the health endpoint works
independently of PostgreSQL availability.

## 5. Establish the React/Vite frontend skeleton

- Create the minimal React and Vite project structure.
- Add npm configuration and scripts.
- Initialize Zustand for shared state.
- Configure `VITE_API_BASE_URL`.
- Add a centralized API module location for future and health API calls.

**Commit after validation:** dependencies install and the frontend starts and builds
without later-phase functionality.

## 6. Update setup documentation

- Update `README.md` with implemented scope and local setup status.
- Document backend, PostgreSQL, frontend, environment, test, and health commands.
- Provide Windows PowerShell commands.
- Link to the constitution and this feature specification.
- Keep claims limited to implemented functionality.

**Commit after validation:** documented commands match the actual project and pass manual
verification.

## 7. Complete final skeleton validation

- Run backend startup and health checks.
- Run the full Pytest command.
- Verify PostgreSQL 17 connectivity independently.
- Install and start the frontend.
- Run the frontend production build and lint script if configured.
- Review Git tracking, ignored `.env` files, CORS, and working-tree state.
- Confirm no later-phase functionality was introduced.

**Commit after validation:** only if a final documentation or configuration correction
requires a separate commit.
