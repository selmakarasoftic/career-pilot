# CareerPilot Roadmap

## Planning Rules

The roadmap follows the professor's ten main phases:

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

Each main phase must be independently verifiable. Main phases may be divided into smaller
task groups or pull requests when needed. Automated testing is a requirement for every
phase, not a separate later phase.

Detailed feature work must use the course workflow:

1. Create a dedicated Git branch.
2. Discuss the feature requirements with the user.
3. Create a dated feature specification directory containing:
   - `requirements.md`
   - `plan.md`
   - `validation.md`
4. Review and approve the specifications before implementation.
5. Implement and validate one numbered task group at a time.
6. Commit each completed task group.
7. Obtain at least one merged pull request for every main phase.
8. Complete at least ten merged pull requests in total.
9. Allow the user to manually push branches and create pull requests.
10. Mark the phase complete only after successful validation and merge.

Backend tests are required for every implementation phase and must run in CI on every pull
request. Testing and documentation are incremental responsibilities, not final-phase
afterthoughts. Phases 1 through 4 were validated locally before CI was introduced. A
minimal backend test workflow is now an immediate prerequisite to Phase 5: it runs their
existing tests in CI and enables automated checks for subsequent pull requests. It does
not include deployment or infrastructure.

Future integrations remain documented at a high level until their course materials are
available and the user explicitly requests implementation.

## Phase 1: Constitution and Skeleton

**Status: Completed — validated and merged in PR #2.**

**Objective:** Establish the project constitution and create the minimal application
skeleton.

**Scope:**

- Review and approve `mission.md`, `tech-stack.md`, and `roadmap.md`.
- Create the FastAPI backend and React/Vite frontend structure.
- Configure local PostgreSQL 17 connectivity.
- Provide a successful `GET /health` endpoint.
- Add `.env.example` files containing placeholder values only.
- Document local setup and startup instructions.
- Add the agent rules file only when the later implementation step requests it.

**Testing and validation:**

- Add and run backend tests for the skeleton and health endpoint.
- Ensure CI will run tests on pull requests once CI is available.

**Done when:**

- The constitution, agent rules, and approved skeleton are committed.
- FastAPI and React/Vite run locally.
- PostgreSQL 17 is reachable by the backend.
- `GET /health` returns a successful JSON response.
- Setup documentation is clear and reproducible.
- No application CRUD functionality has been implemented.

**Dependencies:** None.

## Phase 2: Database Schema

**Status: Completed — validated and merged in PR #4.**

**Objective:** Implement and validate the relational database design.

**Scope:**

- Create at least five application-owned tables, including users.
- Add at least one one-to-many relationship and at least one many-to-many relationship.
- Define models for applications, companies, statuses, interviews, deadlines, skills,
  application-skill associations, personal notes, and required user ownership.
- Configure SQLAlchemy and database migrations.
- Add migration scripts and meaningful seed data.
- Add database tests.

**Testing and validation:**

- Backend tests must verify migrations, seed data, relationships, persistence, and data
  isolation constraints where applicable.
- Tests must run in CI on the pull request.

**Done when:** PostgreSQL migrations apply cleanly, seed data loads successfully, database
tests pass, and the schema meets the table and relationship requirements.

**Dependencies:** Phase 1.

## Phase 3: Authentication

**Status: Completed — validated and merged in PR #6.**

**Objective:** Add registration, login, logout, and authenticated access.

**Scope:**

- Implement registration and login.
- Implement logout and authenticated session or token behavior.
- Hash passwords and never store plaintext passwords.
- Protect API endpoints and frontend pages.
- Enforce user ownership and data isolation.

**Testing and validation:**

- Backend tests must cover registration, login, logout, password hashing, protected
  endpoints, and cross-user access denial.
- Tests must run in CI on the pull request.
- Successful validation completed and the phase was merged in PR #6.

**Done when:** Users can register, log in, and log out securely; protected resources reject
unauthorized access; and automated tests verify data isolation.

**Dependencies:** Phase 2.

## Phase 4: Core Backend

**Status: Completed — validated and merged in PR #8.**

**Objective:** Implement and validate the MVP REST API.

**Scope:**

- Implement validated CRUD operations for applications, companies, statuses, interviews,
  deadlines, skills, application-skill associations, and personal notes.
- Implement application search and filtering by company and status.
- Use Pydantic schemas, JSON responses, `/api` routes, and meaningful HTTP status codes.
- Enforce authenticated ownership for every operation.

**Testing and validation:**

- Backend tests must cover CRUD behavior, validation, filtering, status defaults,
  authorization, and cross-user access prevention.
- Tests must run in CI on the pull request.

**Done when:** Approved endpoints pass Pytest coverage and preserve PostgreSQL persistence
and user isolation.

**Dependencies:** Phases 2 and 3.

## Immediate Prerequisite Before Phase 5: Backend CI

**Status: Completed — validated and merged.**

**Objective:** Run the complete existing backend test suite on every pull request using
the existing PostgreSQL test database setup. This adds automated verification for tests
that were previously validated locally; it does not reopen Phases 1 through 4.

**Scope:**

- Add a GitHub Actions workflow for pull requests.
- Use PostgreSQL 17 and the existing `careerpilot_test` database safeguards.
- Install the existing backend requirements, apply the existing test migrations and seed
  data, and run all backend tests.
- Do not add dependencies, change tests, or introduce deployment behavior.

**Done when:** The workflow passes the complete backend test suite on a pull request and
fails the check when setup or tests fail.

**Dependencies:** Phases 1 through 4.

## Phase 5: Core Frontend

**Status: Completed — validated and merged in PR #11. Both GitHub Actions jobs passed.**

**Objective:** Deliver the responsive React MVP and integrate it with the API.

**Scope:**

- Implement authentication screens and protected frontend pages.
- Implement the personalized dashboard and application statistics.
- Implement applications, companies, interviews, deadlines, skills, and notes.
- Implement search and filtering.
- Use Zustand and centralized API calls in `services/api.js`.
- Provide loading and error states and mobile-first responsive layouts.

**Testing and validation:**

- Backend integration tests must cover frontend-supported API workflows.
- Add focused frontend tests only where they provide clear value.
- Tests required for the phase must run in CI on the pull request.

**Done when:** The MVP workflow is usable through React, CRUD operations work through the
API and PostgreSQL, protected pages enforce authentication, and responsive states are
validated.

**Dependencies:** Phases 3 and 4.

## Phase 6: Automation (n8n)

**Status: Completed — validated and merged in PR #13. Both GitHub Actions jobs passed.**

**Objective:** Add one working n8n workflow connected to CareerPilot.

**Scope:**

- Select a small, realistic workflow, such as interview reminders.
- Connect the workflow to the application within approved security boundaries.
- Commit the n8n workflow export to the repository.
- Document setup using placeholder environment values only.

**Testing and validation:**

- Add backend tests for application endpoints or integration behavior used by the workflow.
- Tests must run in CI on the pull request.

**Done when:** One workflow runs successfully and its export is committed with no live
credentials or secrets.

**Completion record:** The daily 08:00 Europe/Sarajevo interview reminder workflow was
successfully executed in the local n8n browser UI; all three nodes completed and the
controlled email delivery test succeeded. The existing reminder integration tests and
full backend suite passed locally (82 backend tests passed). Both `backend-tests` and
`frontend-build` GitHub Actions jobs passed on PR #13.

**Dependencies:** Stable core backend and course-material requirements.

## Phase 7: MCP Server

**Status: Completed — validated and merged in PR #15.**

**Objective:** Expose selected CareerPilot operations through MCP.

**Scope:**

- Implement an MCP server with at least three working tools.
- Include at least one write tool.
- Demonstrate the tools from an agent.
- Preserve authentication and user data isolation at the MCP boundary.
- Document MCP setup and connection instructions.

**Testing and validation:**

- Backend and MCP tests must cover the tools and authorization behavior.
- Tests must run in CI on the pull request.

**Done when:** Three tools work from an agent, at least one mutates application data safely,
and MCP connection instructions are documented.

**Completion record:** The Phase 7 MCP server was validated and merged in PR #15.
Both `backend-tests` and `frontend-build` GitHub Actions checks passed. The full backend
suite passed 92 tests, and 10 focused MCP tests passed. The official Python MCP SDK
in-memory client test successfully verified tool discovery and invocation. The
`list_applications`, `get_upcoming_interviews`, and `create_application` tools were
demonstrated successfully through Copilot CLI.

**Dependencies:** Stable core API and course-material requirements.

## Phase 8: RAG

**Status: Completed — validated and merged in PR #17. Both GitHub Actions checks passed.**

**Objective:** Add a user-scoped RAG ask feature.

**Scope:**

- Answer questions using only the signed-in user's job descriptions
  (`applications.description`) and personal notes (`personal_notes.content`).
- Use PostgreSQL built-in full-text search against existing records; do not add pgvector,
  vector storage, RAG-only tables, or a separate ingestion pipeline.
- Provide an authenticated `POST /api/rag/ask` endpoint and display source-backed answers
  in the React application.
- Use the user-approved Groq provider with configurable `GROQ_MODEL`, defaulting to
  `openai/gpt-oss-20b`.
- Preserve user isolation during retrieval and answer generation.
- Document setup using placeholder environment values only.

The draft feature specification is in `specs/2026-12-27-rag/`. Its small implementation
groups are: (1) full-text source retrieval, (2) authenticated ask endpoint and grounded
answers, (3) React ask and source display, and (4) documentation and phase validation.

**Testing and validation:**

- Add PostgreSQL-backed tests for retrieval, source output, request validation, and
  cross-user isolation.
- Test no-source and answer-generation failure behavior.
- Validate the frontend loading/error/source states and run its existing build check.
- Tests must run in CI on the pull request.

**Done when:** Approved questions return source-backed answers, unauthorized data cannot
be retrieved, the frontend displays source information, setup is documented, and required
tests pass.

**Completion record:** Phase 8 was validated and merged in PR #17. All GitHub Actions
checks passed. The full backend suite passed 102 tests, 10 focused RAG tests passed, the
frontend production build succeeded, and manual validation with the real Groq API passed.

**Dependencies:** Stable core API and course-material requirements.

## Phase 9: Deployment and CI/CD

**Objective:** Deploy the application and automate validation and releases.

**Scope:**

- Choose and implement the provider only when course requirements define the target.
- Define infrastructure using Terraform.
- Extend the existing pull-request test workflow to deploy every merge to `main`.
- Check the deployed `/health` endpoint after deployment.
- Validate the existing n8n interview reminder workflow against the deployed database
  and configure its production credentials without committing secrets.
- Make the application publicly accessible.
- Document the live URL and deployment setup without credentials.

**Testing and validation:**

- Backend tests run in CI for every pull request.
- The deployment pipeline deploys merges to `main` and verifies the deployed health
  endpoint.
- The existing n8n workflow connects to the deployed database and its reminder query and
  delivery are validated using production-configured credentials.

**Done when:** The public deployment is reachable, Terraform defines the infrastructure,
CI runs backend tests for every pull request, deployment occurs on merges to `main`, the
deployed health check succeeds, and the README includes the live URL.

**Dependencies:** MVP and approved integration work; course deployment requirements.

## Phase 10: Final Polish

**Objective:** Complete final verification and project documentation.

**Scope:**

- Complete a README with the live URL, local setup, test instructions, and MCP connection
  instructions.
- Verify the MVP, data isolation, n8n export, MCP tools, RAG sources, deployment, and CI/CD.
- Remove secrets or sensitive configuration examples.
- Complete final project validation.

**Testing and validation:**

- Run all backend tests and required integration validations.
- Ensure CI runs tests on every pull request and deployed health checks succeed.

**Done when:** The README is complete, at least ten merged pull requests are confirmed,
the MVP acceptance criteria pass, and the project is ready for course submission.

**Dependencies:** Phases 1 through 9.
