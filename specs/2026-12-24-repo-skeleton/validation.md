# Repository Skeleton Validation

No check is considered passed until it is actually verified.

## Automated Checks

### Backend tests

From the backend environment:

```powershell
python -m pytest
```

Expected result:

- The test suite exits successfully.
- The initial health endpoint test passes.

### Frontend dependencies

From `frontend/`:

```powershell
npm install
```

Expected result:

- Dependencies install without dependency-resolution or package errors.

### Frontend development startup

From `frontend/`:

```powershell
npm run dev
```

Expected result:

- Vite starts successfully and reports a local development URL.

### Frontend production build

From `frontend/`:

```powershell
npm run build
```

Expected result:

- The production build completes successfully.

### Frontend lint

If a lint script is configured:

```powershell
npm run lint
```

Expected result:

- The configured lint command exits successfully.

If no lint script exists, this check is not applicable and must not be reported as passed
or failed.

## Manual Backend Checks

Start the backend using the README commands, then verify:

```powershell
curl.exe -i "http://localhost:8000/health"
```

Expected result:

- HTTP response includes `HTTP/1.1 200 OK`.
- Response JSON body is exactly `{"status":"ok"}`.
- The endpoint is accessible without authentication.

For the PostgreSQL-independence check, start the backend with a temporary unreachable
`DATABASE_URL`, for example a syntactically valid PostgreSQL URL on a closed local port.
Do not stop or modify the actual PostgreSQL service.

- Start the backend with the temporary unreachable `DATABASE_URL`.
- Call `/health` using `curl.exe -i`.

Expected result:

- The backend starts successfully.
- `/health` includes `HTTP/1.1 200 OK`.
- `/health` remains independent of database availability and returns exactly
  `{"status":"ok"}`.

## PostgreSQL 17 Connectivity

Verify `DATABASE_URL` points to a local PostgreSQL 17 instance and independently connect
with the documented local tool or command.

Expected result:

- The local PostgreSQL 17 database is reachable.
- No credentials are printed or committed.
- No models, tables, migrations, or seed data are created in this phase.

## CORS Verification

Start the frontend and backend together using the README instructions.

Expected result:

- Requests from the configured local frontend origin are allowed.
- No unrelated origin is granted broad CORS access.

## Environment and Git Checks

Verify the current branch first:

```powershell
git branch --show-current
```

Expected result:

- The current branch is `feature/phase-1-repo-skeleton`.

Create or verify local actual `.env` files without committing them.

Run:

```powershell
git check-ignore backend/.env
git check-ignore frontend/.env
git ls-files backend/.env.example frontend/.env.example
```

Expected result:

- Both actual `.env` paths are ignored.
- Both `.env.example` files are tracked.
- Example files contain placeholders and local URLs only.
- No passwords, API keys, tokens, JWT secrets, or real credentials appear in tracked files.

## Documentation Verification

Review `README.md` and execute its setup commands in a clean local environment.

Expected result:

- The prerequisites and Windows PowerShell commands are accurate.
- Backend setup succeeds.
- PostgreSQL setup and connectivity instructions are accurate.
- Frontend setup and startup commands are accurate.
- Test and health-check instructions match the implementation.
- Links to the constitution and feature specification work.
- README claims are limited to implemented functionality.

## Scope Review

Confirm that the implementation contains no:

- Database models or migrations.
- Seed data.
- CRUD routes or application entities.
- Authentication or authorization.
- n8n workflow.
- MCP server.
- RAG implementation.
- Terraform or deployment pipeline.
- Future AI or integration environment variables.

## Merge Criteria

The feature is ready for a merge pull request only when:

- Backend startup succeeds.
- `GET /health` returns HTTP 200 and exactly `{"status":"ok"}`.
- `python -m pytest` passes.
- Local PostgreSQL 17 connectivity is verified independently.
- Frontend dependencies install successfully.
- `npm run dev` starts successfully.
- `npm run build` succeeds.
- Frontend lint passes if configured.
- CORS allows the local frontend.
- Actual `.env` files are ignored and example files are tracked.
- README instructions match the implementation.
- No later-phase functionality is present.
- Every implementation task group has a meaningful commit.
- The working tree is clean.

The pull request is created and merged manually by the user. The roadmap phase is not
marked complete until the pull request is confirmed merged.
