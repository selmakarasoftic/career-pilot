# CareerPilot Technology Stack

## Technical Objectives

- Provide a maintainable full-stack application with clear separation of responsibilities.
- Use conventional APIs and predictable JSON behavior.
- Isolate user data through backend authorization.
- Support local development with PostgreSQL 17.
- Keep dependencies and infrastructure appropriate for a university project.

## Backend

- Language: Python
- Web framework: FastAPI
- ORM: SQLAlchemy
- Validation and schemas: Pydantic
- Testing: Pytest
- MCP: Official Python MCP SDK
- RAG answer generation: Groq Python SDK
- API prefix: `/api`
- Resource routes use plural names, for example `/api/applications` and `/api/companies`.
- Use standard HTTP methods: `GET`, `POST`, `PUT`, and `DELETE`.
- Return JSON responses with meaningful HTTP status codes.
- Use Pydantic request and response schemas.
- Use FastAPI's standard request-validation and error response formats.
- Avoid unnecessary custom response wrappers.
- Configure CORS for the local React frontend.

For Phase 1, a simple `GET /health` endpoint returning a successful JSON response is
sufficient.

## Frontend

- Library: React
- Build tool: Vite
- State management: Zustand
- API integration: all API calls in a centralized `services/api.js` file
- UI requirements:
  - Mobile-first responsive design
  - Clean, functional, modern presentation
  - Explicit loading states
  - Explicit, user-visible error states

Frontend implementation must not duplicate API request configuration or scatter direct
HTTP calls across components.

## Database

- Database: PostgreSQL
- Local development database: PostgreSQL 17
- Database access: SQLAlchemy
- Environment-specific database configuration: environment variables
- Schema changes must use database migrations.
- The repository must include seed data for meaningful local development and testing.
- Database tests must verify schema behavior, CRUD persistence, relationships, migrations,
  and user data isolation where applicable.
- The application schema must contain at least five application-owned tables, including
  users. RAG-only tables do not count toward this minimum.
- The schema must contain at least one one-to-many relationship and at least one
  many-to-many relationship.

Database design must preserve user ownership and data isolation. Authentication and
authorization will add the required enforcement at the relevant implementation phases.

## Development Environment

- Use a Python virtual environment for the backend.
- Use npm for the React and Vite frontend.
- Use `npm` scripts for frontend setup and startup.
- Document local setup and startup instructions in `README.md`.
- Backend and frontend dependencies must be recorded in their standard project manifests.
- Keep setup commands and requirements clear and reproducible.

## Configuration and Secrets

- Use environment variables for configuration and database credentials.
- Provide `.env.example` files with placeholder values only.
- Never commit actual `.env` files or credentials.
- Never expose passwords, API keys, database passwords, or tokens in source, logs, or
  documentation examples.
- `.env` files and common secret or virtual-environment files must remain excluded by
  Git configuration.

## Architecture

The application uses separate backend and frontend projects with a REST API between them:

```text
React (Vite) <-> FastAPI REST API <-> SQLAlchemy <-> PostgreSQL
```

Keep boundaries clear:

- FastAPI owns API routes and HTTP concerns.
- Pydantic owns request and response validation shapes.
- SQLAlchemy owns database interactions and ORM models.
- React owns presentation and browser interaction.
- Zustand owns shared frontend state.
- `services/api.js` owns HTTP communication with the backend.

## Development Conventions

- Prefer small, focused modules and functions.
- Avoid over-engineering and speculative abstractions.
- Follow existing repository conventions once a codebase structure exists.
- Use descriptive names for API resources, frontend components, and test cases.
- Add tests for behavior that changes or introduces user-visible or security-sensitive
  functionality.
- Keep API behavior consistent across resources.
- Update directly related documentation as implementation changes.

## Testing

- Backend unit and API tests use Pytest.
- Backend tests are required in every implementation phase and must cover behavior added
  or changed by that phase.
- CI must run tests on every pull request.
- Database tests must validate migrations, seed data, persistence, relationships, and
  ownership constraints.
- Tests should cover core CRUD behavior, validation, authentication, and authorization
  once those features are implemented.
- Tests must verify user data isolation and reject unauthorized access.
- Frontend testing may be introduced where it provides clear university-project value,
  but Pytest remains the required Python testing framework.

## Local Deployment

The application initially runs locally with FastAPI, React/Vite, and PostgreSQL. Cloud
hosting provider and infrastructure selection remain provider-neutral decisions for the
later course deployment phase.

The constitution accounts for future deployment, Terraform infrastructure configuration,
and CI/CD. Terraform must define the deployed infrastructure when the deployment phase
begins. CI/CD must run tests on every pull request, deploy every merge to `main`, and
check the deployed health endpoint.

The final project must provide a publicly accessible deployed application and a README
that includes the live URL. Provider selection, infrastructure architecture, and detailed
deployment decisions remain deferred until the relevant course lectures.

## Automation, MCP, and RAG

Future course integrations must remain at a planning level until their implementation
phases are explicitly approved:

- n8n: one working workflow connected to the application, with its workflow export committed
  to the repository.
- MCP: at least three working MCP tools, including at least one write tool, demonstrated
  from an agent.
- RAG: PostgreSQL full-text retrieval over user-owned job descriptions and personal notes,
  with Groq answer generation and source information displayed to the user. Configure the
  provider key through `GROQ_API_KEY`; configure the model through `GROQ_MODEL`, defaulting
  to `openai/gpt-oss-20b`.

Detailed integration, model, provider, and hosting decisions must not be made before the
corresponding course material and implementation specifications are approved. The Phase 8
Groq and model choices are approved in `specs/2026-12-27-rag/requirements.md`.

## Security Rules

- Passwords must be stored securely using an appropriate password-hashing library.
- Authentication tokens, if introduced, must be stored and transmitted securely.
- Protected endpoints must enforce the authenticated user's identity.
- Authorization checks must be performed for every access to user-owned records.
- CORS must allow the local frontend without unnecessarily exposing production origins.
