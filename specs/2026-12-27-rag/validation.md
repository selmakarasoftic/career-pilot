# CareerPilot RAG Validation

No validation item is considered passed until it is run and reviewed. This approved
document defines planned checks only; no implementation validation has been performed.

## Retrieval

Verify against the existing PostgreSQL test database:

- A matching application description can be retrieved as a `job_description` source.
- A matching personal note can be retrieved as a `personal_note` source.
- Each source includes its record ID, owning application ID, job title, and relevant
  excerpt.
- Updated and newly created source text is searchable without a separate ingestion step.
- A query with no matching source returns no source rows.
- A matching record owned by another user is never returned.
- Retrieval uses built-in PostgreSQL functionality and does not require pgvector, an
  extension, a vector service, or a schema migration.

## Ask API and Security

Verify:

- An unauthenticated request is rejected.
- A valid authenticated request searches only that user's descriptions and notes.
- Blank or whitespace-only questions receive the standard validation error response.
- The answer response includes an `answer` and `sources`.
- Every returned source belongs to the authenticated user and has the required metadata.
- Answers use retrieved source context only; unsupported questions receive an
  insufficient-information answer rather than unsupported claims.
- No-match answers return an empty source list.
- Retrieval and answer-generation failures are visible errors, not empty successful
  responses.
- Request input cannot select or override a user ID.
- Missing `GROQ_API_KEY` returns a clear configuration error without making a provider call.
- Groq API failures and empty provider responses return explicit errors without exposing
  credentials or raw provider details.
- Automated tests use a mocked Groq client and make no live provider requests.
- `GROQ_MODEL` is configurable and defaults to `openai/gpt-oss-20b`.

## Frontend

Verify:

- The ask request is made through `services/api.js` with the user's access token.
- The authenticated UI shows the answer and identifies each source with its type,
  application title, and excerpt.
- Loading, API error, no-source, and expired-authentication states are visible and usable.
- No component issues a direct HTTP request.
- The existing frontend production build succeeds.

## Backend Tests and CI

Verify:

- Focused retrieval and API tests pass using the configured `careerpilot_test` PostgreSQL
  database.
- Tests cover source matching, metadata, validation, no-match, answer/source behavior, and
  cross-user isolation.
- The full backend test suite passes.
- Required backend tests and the existing frontend build job pass in CI on the pull
  request.

## Configuration and Scope Review

Verify:

- Provider/model requirements were confirmed with the user before implementing answer
  generation.
- Documentation contains only placeholder configuration values.
- No actual `.env` file, token, password, or provider credential is committed or logged.
- No vector extension, vector store, RAG-only table, unsupported source type, deployment
  infrastructure, or out-of-scope feature was added.

## Commands

From `backend/`, run the focused RAG retrieval and API tests using the existing project
environment:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rag_retrieval.py tests/test_rag_api.py
.\.venv\Scripts\python.exe -m pytest
```

Run the frontend's existing production build command from `frontend/`; record the exact
repository-defined command and results after implementation.
