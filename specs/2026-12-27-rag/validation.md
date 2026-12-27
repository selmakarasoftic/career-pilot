# CareerPilot RAG Validation

No validation item is considered passed until it is run and reviewed. This approved
document records the planned checks and the actual validation results below.

## Retrieval

Verify against the existing PostgreSQL test database:

- A matching application description can be retrieved as a `job_description` source.
- A matching personal note can be retrieved as a `personal_note` source.
- Each source includes its record ID, owning application ID, job title, and relevant
  excerpt.
- Updated and newly created source text is searchable without a separate ingestion step.
- A query with no matching source returns no source rows.
- Matching descriptions and personal notes owned by another user are never returned.
- Updating a description or note makes its current text searchable and its old text
  unsearchable.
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
- The generation request contains only the question, user-scoped retrieved excerpts, and
  source/application metadata; a no-match request does not call Groq.
- Prompt instructions distinguish job-description requirements from candidate experience
  documented in personal notes.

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

- The user approved Groq and `openai/gpt-oss-20b`, configurable through `GROQ_MODEL`.
- Documentation contains only placeholder configuration values.
- No actual `.env` file, token, password, or provider credential is committed or logged.
- No vector extension, vector store, RAG-only table, unsupported source type, deployment
  infrastructure, or out-of-scope feature was added.
- Both full-text source queries filter by the authenticated owner. Personal-note results
  also join to an application with the same owner ID.
- Retrieval ranks lexical matches and returns at most five excerpts. It does not provide
  semantic vector search and may miss relevant text without overlapping search terms.
- Groq receives the ask question and matched excerpts/metadata, not the user's entire
  corpus. Model answers can still be inaccurate despite grounding instructions and should
  be checked against the displayed sources.

## Commands

From `backend/`, run the focused RAG retrieval and API tests using the existing project
environment:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rag_retrieval.py tests/test_rag_api.py
.\.venv\Scripts\python.exe -m pytest
```

From `frontend/`, run the existing production build:

```powershell
npm run build
```

## Phase 8 Task Group 4 Validation Record

Validation completed locally on 2026-12-27.

### Automated checks

- Focused RAG tests:
  `.\.venv\Scripts\python.exe -m pytest tests/test_rag_retrieval.py tests/test_rag_api.py`
  - Passed: 10 tests.
  - Includes tests that updated application descriptions and personal notes are searched
    using their current text, and that another user's matching personal note is excluded.
- Full backend suite:
  `.\.venv\Scripts\python.exe -m pytest`
  - Passed: 102 tests, 5 deprecation warnings.
  - Warnings are existing Starlette/HTTPX and deprecated HTTP status constant warnings;
    there were no test failures.
- Frontend build:
  `npm run build`
  - Passed with Vite 7.3.8.

### Manual provider checks

The user confirmed manual validation with the real Groq provider using synthetic
application data:

- An answer displayed both job-description and personal-note sources.
- An unmatched question showed the no-source state.
- Source excerpts had no raw `<b>` tags and answers had no raw Markdown markers.
- The updated answer separated employer requirements from experience documented in notes
  and attributed note claims.

Automated tests use a mocked Groq client and make no live provider requests.

### Source relevance and security review

- Application-description retrieval filters by the authenticated owner ID.
- Personal-note retrieval filters by the note owner and joins to an application with the
  same owner ID. Focused tests verify foreign descriptions and personal notes are excluded.
- The endpoint does not accept a user ID. It retrieves at most five ranked excerpts for
  the authenticated user and sends the question, those excerpts, and source/application
  metadata to Groq. Unmatched questions do not call Groq.
- React renders answers and excerpts as text; it does not interpret source content as
  HTML. The generation prompt treats source excerpts as untrusted text.
- The Groq API key remains backend-only. The tracked environment example contains a
  placeholder, and the local `.env` is ignored by Git.
- No schema migration, RAG table, vector extension, new dependency, or Phase 9 work was
  added for this task group.

### Known limitations

- Retrieval is lexical PostgreSQL full-text search using OR matching over question terms,
  ranked by `ts_rank`, with a maximum of five excerpts. It can return weak matches and
  can miss semantically related text that shares no terms with the question.
- Prompt instructions and source display improve grounding but cannot guarantee that a
  model answer is correct. Users should check claims against the cited excerpts.
- Personal notes are not independently verified, and matched excerpts are sent to Groq
  for generation as documented in the README.

CI was not run; no branch was pushed and no pull request was created.
