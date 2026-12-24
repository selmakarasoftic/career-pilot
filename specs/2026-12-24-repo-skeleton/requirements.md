# Repository Skeleton Requirements

## Phase

Repository Skeleton follow-on to the Constitution and Skeleton phase. The project
constitution was completed and merged in PR #1.

## Objective

Create the minimal runnable FastAPI and React/Vite repository structure for local
development while deferring database models, migrations, CRUD operations, authentication,
and all future integrations.

## Approved Branch

- Branch: `feature/phase-1-repo-skeleton`
- Implementation must verify that the current Git branch is `feature/phase-1-repo-skeleton`
  before implementation begins.
- Pull request and merge: created and performed manually by the user
- Implementation commits: one meaningful commit per completed numbered task group
- Commit the approved `requirements.md`, `plan.md`, and `validation.md` documents before
  implementation task groups begin.

## Repository Structure

Use separate sibling directories:

```text
backend/
frontend/
specs/
.github/
README.md
.gitignore
```

Keep the structure simple and modular. Do not create unnecessary directories for future
application phases.

## Technology Stack

- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Frontend: React, Vite, Zustand
- Database: PostgreSQL 17
- Backend tests: Pytest
- Package management: Python virtual environment and npm
- Local API communication: CORS with the local React origin

## Backend Scope

Create the minimum FastAPI application structure needed to start locally.

The backend must:

- Load configuration through environment variables.
- Read `DATABASE_URL` for optional SQLAlchemy configuration.
- Read `CORS_ORIGINS` for frontend CORS configuration.
- Expose public `GET /health`.
- Return HTTP 200 and the exact JSON body `{"status":"ok"}`.
- Start successfully even if PostgreSQL is unavailable.
- Keep `/health` independent of authentication and database availability.
- Not define database models, tables, migrations, seed data, or CRUD routes.

Do not introduce JWT secrets, AI API keys, or environment variables for future phases.

## SQLAlchemy Configuration Scope

Provide minimal SQLAlchemy configuration for the local PostgreSQL 17 database using
`DATABASE_URL`.

This phase must:

- Verify local PostgreSQL 17 connectivity independently.
- Keep database credentials out of source control.
- Document local connection setup.

This phase must not create database models or perform schema changes.

## Frontend Scope

Create a minimal React/Vite application.

The frontend must:

- Start using Vite.
- Use Zustand as state management.
- Read `VITE_API_BASE_URL` from its environment configuration.
- Include loading and error behavior only if it has an actual implemented API use case.
- Provide no later-phase application functionality.

All API requests must use a centralized `src/services/api.js` module once API requests are
introduced. The initial health check, if included, must use that module.

## Environment Configuration

Create:

- `backend/.env.example`
- `frontend/.env.example`

Backend placeholders:

- `DATABASE_URL`
- `CORS_ORIGINS`

Frontend placeholders:

- `VITE_API_BASE_URL`

Use only non-secret local-development placeholder values. Actual `.env` files must remain
excluded by Git. `.env.example` files must be tracked.

## README Scope

Update `README.md` with:

- A brief CareerPilot overview.
- Current development status.
- Technology stack and prerequisites.
- Repository directory structure.
- Python virtual environment and backend dependency setup.
- PostgreSQL 17 local setup and connectivity instructions.
- Configuration through `.env.example` files.
- Backend startup commands.
- Frontend npm installation and startup commands.
- Health endpoint verification and exact expected response.
- Initial Pytest command.
- Links to the constitution and this feature specification.
- Windows PowerShell copy-pastable commands.

Document only implemented functionality. Do not imply that future features are available.

## Explicitly Deferred

The following remain out of this skeleton phase:

- Database models, tables, migrations, and seed data.
- Registration, login, logout, and authorization.
- Application, company, interview, skill, deadline, and note CRUD.
- n8n workflows.
- MCP server.
- RAG.
- Terraform.
- Production deployment and CI/CD implementation.

## Dependencies

This specification depends on:

- Approved `specs/mission.md`
- Approved `specs/tech-stack.md`
- Approved `specs/roadmap.md`
- Merged constitution work in PR #1
