# CareerPilot MCP Server Validation

No validation item is considered passed until it is run and reviewed.

## MCP Setup

Verify:

- The Python MCP SDK dependency is declared in `backend/requirements.txt`.
- The MCP stdio entry point starts successfully.
- `CAREERPILOT_MCP_ACCESS_TOKEN` is read from the environment.
- No real JWT, password, or database credential is present in source or documentation.
- The MCP server exposes exactly `list_applications`, `get_upcoming_interviews`, and
  `create_application`.

## Authentication

Verify:

- A missing `CAREERPILOT_MCP_ACCESS_TOKEN` fails tool execution clearly.
- A malformed token fails tool execution clearly.
- An expired token fails tool execution clearly.
- A token whose subject is no valid user fails tool execution clearly.
- A valid token resolves exactly one authenticated user.
- The JWT is validated and the authenticated user is resolved on every MCP tool call.
- The authenticated user is not cached.
- No MCP tool accepts a user ID override.

## `list_applications`

Verify:

- The tool lists only applications owned by the token-authenticated user.
- An application owned by another user is not returned.
- Optional `company_id` filtering returns only the user's matching applications.
- A foreign or nonexistent `company_id` produces a clear authorization/not-found error.
- Optional `status_code` filtering uses the existing accepted status values.
- An invalid `status_code` is rejected.
- Omitting both filters returns all applications owned by the user.

## `get_upcoming_interviews`

Verify:

- The tool returns only `scheduled` interviews owned by the authenticated user.
- Interviews at or after the current time are included.
- Interviews more than seven days in the future are excluded.
- Past interviews are excluded.
- Completed and cancelled interviews are excluded.
- Interviews owned by another user are not returned.
- Returned fields do not expose password, password hash, or unrelated user data.

## `create_application`

Verify:

- A valid create request inserts an application for the token-authenticated user.
- `status_code` defaults to `saved` when omitted.
- The existing validation constraints are enforced for `company_id`, `status_code`,
  `job_title`, `job_url`, `description`, and `applied_at`.
- A company owned by another user or nonexistent company is rejected.
- The tool never creates an application for a user selected from tool input.
- Successful output identifies the created application and uses JSON-compatible values.

## Backend Tests

Run focused MCP tests and the existing backend suite:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest tests/test_mcp_server.py
.\.venv\Scripts\python.exe -m pytest
```

Tests must cover authentication, all three tools, validation, and cross-user isolation.
The exact test module name may be adjusted only if it remains focused and is reflected
in this validation document.

## Copilot CLI Demonstration

Verify from Copilot CLI:

- The MCP server is discoverable and connects using stdio.
- `list_applications` is callable and returns only the token-authenticated user's data.
- `get_upcoming_interviews` is callable and returns the next seven days of scheduled
  interviews.
- `create_application` is callable and creates an application owned by the same user.
- The write demonstration uses controlled test data.
- The same demonstration does not expose the token or database credentials.

The final validation record should identify the exact prompts used, sanitized result
summaries, and any known MCP client limitation.

## Documentation and Security Review

Verify:

- README setup lists the stdio launch command and placeholder token.
- README lists the MCP tools and Copilot CLI connection instructions.
- No real JWT or database credential is committed.
- No real `.env` file or credential value is introduced.
- No REST, frontend, RAG, n8n, Terraform, deployment, or out-of-scope change is included.
- The implementation does not change the database schema.
