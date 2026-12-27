# CareerPilot RAG Implementation Plan

This specification is approved. Do not begin implementation until the user explicitly
requests it. Complete one numbered task group at a time and commit each completed group
separately.

## 1. Add PostgreSQL full-text source retrieval

- Implement a focused backend retrieval function for `applications.description` and
  `personal_notes.content`.
- Query existing records directly; do not add embedding storage, RAG tables, a vector
  extension, or an ingestion/synchronization process.
- Require the authenticated owner ID as a retrieval input and apply it to every source
  query.
- Return ranked source excerpts with source type, source ID, application ID, and job title.
- Add focused PostgreSQL-backed tests for matching both source types, empty results, and
  cross-user isolation.

**Commit after validation:** the retrieval tests pass against `careerpilot_test`.

## 2. Add the authenticated ask endpoint and grounded answers

- Add the Groq Python SDK dependency and read `GROQ_API_KEY` and `GROQ_MODEL` from
  settings. Default the model to `openai/gpt-oss-20b`.
- Add request and response schemas and the protected `POST /api/rag/ask` route.
- Reject blank questions using standard FastAPI/Pydantic validation.
- Pass only the current user's retrieved excerpts to Groq, and instruct the model to treat
  source text as untrusted data and answer only from that context.
- Return an answer and the corresponding source metadata; when retrieval finds no evidence,
  return an insufficient-information answer and no sources without calling Groq.
- Return clear configuration and provider errors without exposing credentials or raw
  provider response details.
- Add API tests using a mocked Groq client for authentication, validation,
  answer/source output, no evidence, provider failures, and cross-user isolation.

**Commit after validation:** focused RAG API and retrieval tests pass without live Groq
requests.

## 3. Add the frontend ask experience

- Add an authenticated ask interaction in the existing React application.
- Add its request function to `frontend/src/services/api.js`; components must not make
  direct HTTP requests.
- Display the answer, source type, related application title, and excerpt.
- Provide loading, error, empty-source, and authentication states consistent with the
  existing application.

**Commit after validation:** the ask flow displays answers and their sources and the
existing frontend build check passes.

## 4. Document and complete phase validation

- Document the ask feature and only the provider configuration approved for this phase.
- Use placeholders only; do not commit credentials or actual `.env` files.
- Run the focused RAG tests, the full backend suite, and the existing frontend build.
- Review source queries, response content, documentation, and Git changes for isolation
  failures, secrets, and scope drift.

**Commit after validation:** required CI checks pass and the final scope/security review
finds no violations.
