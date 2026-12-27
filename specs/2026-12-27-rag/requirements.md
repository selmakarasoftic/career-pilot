# CareerPilot RAG Requirements

## Phase and Approval Status

- Phase: 8 - RAG
- Specification status: Approved by the user
- Approved planning decisions:
  - Use PostgreSQL full-text search without pgvector or a vector store.
  - Search only application job descriptions and personal notes.
  - Defer model and provider selection; define a sourced-answer contract first.
- Approved branch: `feature/phase8-rag`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Provide an authenticated ask feature that answers questions from the signed-in user's
CareerPilot job descriptions and personal notes, and displays the supporting sources.

## Scope and Data Sources

- Search `applications.description` as job-description content and
  `personal_notes.content` as personal-note content.
- Use PostgreSQL's built-in full-text search against the existing records at query time.
  New content and edits must be searchable without a separate ingestion or embedding
  synchronization process.
- Do not add pgvector, an external vector store, RAG-only tables, or a database extension.
  No schema migration is expected for the selected approach.
- Use the existing PostgreSQL deployment path; do not introduce a database-specific cloud
  service or require extension support from a future hosting provider.
- Include only records owned by the authenticated user. Do not search other users' rows,
  even if a foreign row matches the question.
- Do not include company data or other application fields as retrieval sources.

## Ask Feature Requirements

1. Provide a protected `POST /api/rag/ask` endpoint using the existing bearer
   authentication and `/api` route conventions.
2. Validate that the question contains non-whitespace text and reject invalid requests
   using FastAPI/Pydantic validation behavior.
3. Retrieve relevant matches from the current user's job descriptions and personal notes
   using PostgreSQL full-text search. Return source excerpts and enough metadata to
   identify each source.
4. Generate the answer using only the retrieved source context. Do not claim facts that
   are unsupported by the retrieved text.
5. When no relevant source is found, return a clear insufficient-information answer with
   an empty sources list rather than inventing an answer.
6. Return JSON containing an `answer` and a `sources` list. Each source must identify its
   type (`job_description` or `personal_note`), source record ID, associated application
   ID and job title, and a relevant excerpt.
7. Display the answer and its source list in the authenticated React experience. The
   frontend must not make direct HTTP requests; use `services/api.js`.
8. Show explicit loading, request error, and no-source states. Authentication failures
   must follow existing frontend authentication behavior.
9. Report answer-generation or retrieval failures explicitly; do not silently return an
   empty or success-shaped answer after an error.

## Answer Generation Decision Gate

The model and provider are intentionally unspecified. Lab Guide 04 and the separate
Project Requirements were not present in the repository when this specification was
prepared.
Before implementing the generation task group, confirm the course-approved model/provider
requirements with the user. Do not add a provider dependency, credentials, or environment
configuration until that decision is approved. Any documented configuration must use
placeholders only.

## Security and Privacy

- Require authentication for the ask endpoint.
- Apply the authenticated user's ID to every source retrieval query before ranking or
  selecting results.
- Do not accept a user ID or ownership override as request input.
- Do not expose other users' source text, record identifiers, or application metadata.
- Do not log access tokens, database credentials, or private note contents.
- Keep all source selection and authorization on the backend.

## Testing and Documentation

- Add backend tests for full-text retrieval, source metadata, no-match behavior, request
  validation, and cross-user isolation.
- Use the existing PostgreSQL test database configuration for full-text and API tests.
- Add tests for grounded answer/source behavior after the generation provider is approved.
- Tests must run in CI on the pull request.
- Document local setup and any approved provider configuration with placeholders only.
- Validate the frontend ask flow and source display and run the repository's existing
  frontend build check.

## Explicitly Out of Scope

- pgvector, embeddings, vector databases, or hybrid vector/full-text retrieval.
- Uploaded documents or ingestion pipelines.
- Sources other than job descriptions and personal notes.
- Conversation history, multi-turn memory, web search, or automatic job data enrichment.
- Changes to existing application or note CRUD behavior.
- Provider/model selection before course requirements are confirmed.
- Deployment infrastructure or provider-specific cloud changes.

## Dependencies

- Approved constitution: `specs/mission.md`, `specs/tech-stack.md`, and
  `specs/roadmap.md`.
- Existing PostgreSQL application and test databases.
- Existing application descriptions, personal notes, authentication, and ownership rules.
- Explicit approval of this specification before implementation.
- User confirmation of course-approved generation provider/model requirements before the
  task group that introduces answer generation.
