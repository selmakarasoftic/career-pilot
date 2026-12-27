# CareerPilot MCP Server Requirements

## Phase and Approval Status

- Phase: 7 - MCP Server
- Specification status: Approved
- Approved branch: `feature/phase7-mcp-server`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Expose a minimal Python MCP server for CareerPilot with exactly three tools:

- `list_applications`
- `get_upcoming_interviews`
- `create_application`

The server must reuse existing backend logic and preserve JWT authentication and
per-user data isolation.

## Approved Scope

- Implement the MCP server using the Python MCP SDK.
- Run the server with stdio transport for local MCP clients.
- Require a CareerPilot JWT through the `CAREERPILOT_MCP_ACCESS_TOKEN` environment
  variable.
- Decode that token and resolve the authenticated user for every MCP tool call.
- Reuse existing Pydantic application schemas and SQLAlchemy models.
- Reuse existing application ownership and interview/application queries.
- Expose read and write behavior only through the three named tools.
- Demonstrate all three tools from GitHub Copilot CLI.
- Document MCP setup and connection instructions.

## Tool Requirements

1. `list_applications` returns applications owned by the authenticated user.
2. `list_applications` may accept optional `company_id` and `status_code` arguments.
3. `company_id` must belong to the authenticated user before applications are filtered.
4. `status_code` accepts only `saved`, `applied`, `interviewing`, `offer_received`,
   `rejected`, and `withdrawn`.
5. `list_applications` must not leak applications owned by another user.
6. `get_upcoming_interviews` returns only `scheduled` interviews owned by the
   authenticated user.
7. `get_upcoming_interviews` includes interviews scheduled at or after the current
   time and at or before seven calendar days from the current time.
8. `get_upcoming_interviews` must include the interview fields needed to identify the
   interview and its associated application.
9. `get_upcoming_interviews` must not include interviews owned by another user.
10. `create_application` accepts the existing `ApplicationCreate` fields:
    `company_id`, `status_code`, `job_title`, `job_url`, `description`, and `applied_at`.
11. `create_application` must set the owner from the authenticated MCP user, never from
    tool input.
12. `create_application` must verify that `company_id` belongs to the authenticated user.
13. `create_application` must default `status_code` to `saved`.
14. `create_application` must reject invalid status codes and required-field validation
    errors consistently with the existing API.
15. Every tool result must be structured JSON-compatible data or a clear validation,
    authentication, or authorization error.

## Authentication and Isolation

16. The MCP process must read `CAREERPILOT_MCP_ACCESS_TOKEN` from the environment.
17. The token must be a valid, unexpired CareerPilot JWT issued for the configured user.
18. The token must contain a valid `sub` value that resolves to an existing user.
19. Missing, invalid, or expired tokens must cause tool calls to fail with an
    authentication error.
20. The MCP server must not accept a user ID as tool input.
21. Every database query for applications or interviews must include the authenticated
    user ID.
22. `create_application` must verify company ownership before inserting.
23. No tool may expose password hashes, password fields, or unrelated user records.
24. Tokens and database credentials remain outside source files and Git.

## Reuse and Boundary Requirements

25. MCP code must reuse existing application validation shapes, ORM models, database
    session configuration, JWT decoding, and user ownership logic.
26. MCP code must not bypass FastAPI or duplicate backend authorization rules.
27. A shared backend service or helper may be added if it removes duplication while
    keeping the MCP boundary thin.
28. The MCP server must remain under a clearly named backend or integration directory.
29. No REST route is required for MCP tools unless a later approved specification adds
    one.

## Documentation

30. The README must document:
    - the stdio MCP launch command;
    - the `CAREERPILOT_MCP_ACCESS_TOKEN` placeholder;
    - Copilot CLI MCP configuration;
    - user data isolation behavior;
    - and a short demonstration of all three tools.
31. Documentation must contain placeholders only and no real JWT or database credential.

## Explicitly Out of Scope

- Streamable HTTP or SSE MCP transport.
- MCP tool parameters for selecting a user or bypassing authentication.
- Multiple authenticated users in one MCP process.
- MCP tools beyond the three named tools.
- Updating or deleting applications through MCP.
- Interview creation or updates through MCP.
- Company creation through MCP.
- Pagination or response caching.
- RAG, n8n, Terraform, deployment, or frontend changes.
- Adding new database tables or changing the database schema.

## Dependencies

- Approved constitution:
  - `specs/mission.md`
  - `specs/tech-stack.md`
  - `specs/roadmap.md`
- Stable Phase 4 application and interview APIs.
- Existing JWT authentication and user ownership logic.
- Existing PostgreSQL test database configuration.
- Explicit user approval of this specification before implementation.
