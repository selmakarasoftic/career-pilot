# CareerPilot repository guidance

## Repository state

This repository currently contains the project README, Git configuration, and the approved
SDD constitution under `specs/`. The FastAPI backend, React frontend, database code,
tests, CI workflows, infrastructure, n8n export, MCP server, and RAG implementation do
not exist yet.

Read `specs/mission.md`, `specs/tech-stack.md`, and `specs/roadmap.md` before making
project changes. Those documents define the approved scope and implementation order.

## Build and test commands

No build, test, lint, or start commands exist in the repository yet because the application
skeleton has not been created.

Do not invent package scripts or assume framework layout. When implementing a later phase,
add the repository's actual commands to this file if they are not already documented.

For this repository's planned stack:

- Backend testing will use Pytest.
- The backend virtual environment and frontend npm setup will be documented in `README.md`
  during the skeleton phase.
- A single Pytest test should use its node ID, for example:
  `pytest tests/test_module.py::test_name`
- Once manifests and scripts exist, use the project-defined commands rather than replacing
  them with generic alternatives.

## Planned architecture

The target application is split into a Python API and a React browser client:

```text
React + Vite -> FastAPI REST API -> SQLAlchemy -> PostgreSQL
```

Responsibilities are intentionally separated:

- FastAPI owns routes and HTTP behavior.
- Pydantic owns request and response validation.
- SQLAlchemy owns ORM models and database access.
- PostgreSQL is the persistent store.
- React owns presentation and browser interactions.
- Zustand owns shared frontend state.
- Every frontend HTTP call belongs in `services/api.js`; components and stores must not
  make direct HTTP calls.

The implementation follows these ten main phases:

1. Constitution and Skeleton
2. Database Schema
3. Authentication
4. Core Backend
5. Core Frontend
6. Automation (n8n)
7. MCP Server
8. RAG
9. Deployment and CI/CD
10. Final Polish

Do not start a later phase before the corresponding feature specification and phase
requirements are approved.

## API conventions

- Application routes use the `/api` prefix.
- Use plural resource names, such as `/api/applications` and `/api/companies`.
- Use standard REST methods and meaningful HTTP status codes.
- Return JSON and use FastAPI/Pydantic validation formats.
- Do not add custom response wrappers unless a later approved specification requires them.
- Configure CORS for the local React frontend.

The MVP domains are users, companies, applications, statuses, interviews, deadlines,
skills, application-skill associations, and personal notes.

Application statuses are:

- `Saved` (default)
- `Applied`
- `Interviewing`
- `Offer Received`
- `Rejected`
- `Withdrawn`

## Data and security conventions

- The database must contain at least five application-owned tables, including `users`.
- RAG-only tables do not satisfy the five-table requirement.
- The schema must include at least one one-to-many relationship and one many-to-many
  relationship.
- Use migrations and commit meaningful seed data.
- Add database tests for migrations, seed data, persistence, relationships, and isolation.
- Passwords must use secure hashing.
- Protected API endpoints and frontend pages must enforce authentication.
- Every operation on user-owned data must verify ownership.
- Never commit `.env` files, passwords, API keys, database credentials, or tokens.
- `.env.example` files may contain placeholders only.

## Spec-Driven Development workflow

For each implementation phase:

1. Work on a dedicated Git branch.
2. Discuss and define the requirements.
3. Create a dated feature specification directory with `requirements.md`, `plan.md`, and
   `validation.md`.
4. Review and obtain explicit user approval of the feature specification before beginning
   implementation.
5. Implement and validate one numbered task group at a time.
6. Commit each completed task group.
7. Do not mark the roadmap phase as completed until validation succeeds and confirmation
   is received that its pull request has been merged.
8. Obtain at least one merged pull request for the phase.

Keep work divided into small, independently verifiable changes. Testing and documentation
must be updated incrementally with implementation.

## Git and pull request workflow

- Never run `git push`.
- Never run `gh pr create` or create pull requests through GitHub MCP tools.
- Never merge pull requests through GitHub MCP tools or any other mechanism.
- The user performs all pushing, pull request creation, and merging manually.
- Never mark a roadmap phase complete based only on implementation or validation; require
  successful validation and confirmation that the pull request was merged.

## Course integration conventions

- n8n: commit the exported workflow for at least one working application-connected workflow.
- MCP: provide at least three working tools, including at least one write tool, demonstrated
  from an agent.
- RAG: add source-backed answers over application data or documents and prevent cross-user
  retrieval.
- Terraform: define the deployed infrastructure in the deployment phase.
- CI: tests must run on every pull request; merges to `main` must deploy and check the
  deployed `/health` endpoint.
- The README must eventually contain the live URL, local setup instructions, test
  instructions, and MCP connection instructions.

Detailed provider, model, hosting, n8n, MCP, and RAG implementation decisions must remain
deferred until their corresponding course phase and specification.
