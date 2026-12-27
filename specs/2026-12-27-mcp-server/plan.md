# CareerPilot MCP Server Implementation Plan

This specification is approved. Implementation must not start until the user gives
explicit instruction to execute a task group.

## 1. Establish MCP boundaries and authentication

- Add the Python MCP SDK dependency to the existing backend manifest.
- Create a minimal MCP integration package and stdio entry point.
- Add a single environment variable contract for `CAREERPILOT_MCP_ACCESS_TOKEN`.
- Validate the JWT and resolve the authenticated user on every MCP tool call.
- Reuse existing JWT decoding and user lookup behavior.
- Do not cache the authenticated user.
- Fail tool calls clearly if the token is missing, invalid, expired, or refers to no
  existing user.

**Commit after validation:** MCP package setup and authentication tests pass.

## 2. Extract or reuse focused application logic

- Reuse `ApplicationCreate`, `ApplicationResponse`, `ApplicationStatus`, and existing
  ORM models.
- Add or refine shared backend service functions only where route and MCP behavior can
  use the same logic.
- Preserve existing company ownership and application ownership checks.
- Keep MCP tool handlers thin and avoid changing FastAPI route behavior unnecessarily.

**Commit after validation:** focused reuse and application logic tests pass.

## 3. Implement the three MCP tools

- Implement `list_applications` with optional `company_id` and `status_code`.
- Implement `get_upcoming_interviews` with a fixed seven-day future window and
  `scheduled` status filter.
- Implement `create_application` with the existing `ApplicationCreate` fields.
- Return JSON-compatible dictionaries or lists from each tool.
- Map validation and ownership failures to clear MCP errors without exposing sensitive
  details.

**Commit after validation:** each tool has passing focused Pytest coverage.

## 4. Add MCP tests and isolation coverage

- Test successful token resolution and tool behavior for the configured user.
- Test missing, invalid, and expired token behavior.
- Test `list_applications` ownership and optional company/status filtering.
- Test upcoming interview filtering and cross-user exclusion.
- Test successful application creation and rejection of another user's company.
- Test validation of invalid status codes and invalid create fields.
- Keep tests focused on behavior introduced or changed by the MCP server.

**Commit after validation:** the MCP test module and relevant existing backend suite pass.

## 5. Document and demonstrate the MCP server

- Document local stdio setup and the `CAREERPILOT_MCP_ACCESS_TOKEN` placeholder.
- Document Copilot CLI MCP configuration using placeholder values only.
- Start the MCP server locally and demonstrate `list_applications`,
  `get_upcoming_interviews`, and `create_application` from Copilot CLI.
- Use controlled test data and verify that the write operation creates only for the
  token-authenticated user.
- Add a short README section with commands and the tool purpose.
- Review source, docs, environment files, and Git state for secrets or scope drift.

**Commit after validation:** documentation and manual Copilot CLI demonstration pass.

## Task Validation Order

1. Authentication and shared logic.
2. Read tools.
3. Write tool.
4. Cross-user isolation and validation tests.
5. Documentation and live agent demonstration.
6. Final full backend test suite and scope review.
