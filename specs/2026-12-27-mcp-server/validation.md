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
.\.venv\Scripts\python.exe -m pytest tests/test_mcp_auth.py tests/test_mcp_tools.py
.\.venv\Scripts\python.exe -m pytest
```

Tests must cover authentication, all three tools, validation, and cross-user isolation.
The exact test module name may be adjusted only if it remains focused and is reflected
in this validation document.

## Task Group 5 Final Test Result

The full backend suite passed:

```text
92 passed, 5 warnings
```

Warnings were existing FastAPI/Starlette deprecation warnings. No test failures or
MCP-specific infrastructure failures occurred.

## Compliance Review Results

### Automated checks completed

- Official MCP Python SDK: `mcp==1.30.0` is declared in `backend/requirements.txt`
  and installed in the backend virtual environment.
- MCP SDK in-memory client test: passed. It discovered exactly the three approved
  tools and invoked `list_applications` through the installed SDK.
- Missing, malformed, expired, valid, and deleted-user authentication behavior:
  passed through focused MCP authentication tests.
- Missing JWT behavior through all three MCP tool entry points: passed.
- Application list isolation, company/status filtering, invalid status rejection,
  foreign-company rejection, and cross-user exclusion: passed.
- Upcoming interview filtering: passed for scheduled, past, completed, cancelled,
  more-than-seven-days, and other-user rows.
- Application creation: passed default status, validation, foreign-company rejection,
  and a database-row assertion for the authenticated owner and owned company.
- Invalid status through both list and create MCP interfaces: passed.
- Full backend suite: 92 passed, 5 deprecation warnings.

### Manual checks previously completed

- The MCP stdio server was registered and run successfully through Copilot CLI.
- All three tools were demonstrated through Copilot CLI.
- The created application was verified in the CareerPilot frontend.
- The JWT was removed after the demonstration and was not committed.

No manual Copilot demonstration was repeated for this compliance review.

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

## Task Group 5 Manual Record

- MCP server configuration: Completed successfully with the local stdio server.
- Fresh JWT source: CareerPilot login endpoint, obtained in the local shell only.
- `list_applications`: Completed. Returned Junior Software Engineer, application ID 3,
  company ID 3.
- `get_upcoming_interviews`: Completed initially with an empty result. It returned the
  newly scheduled Technical interview, ID 4, after the interview was added.
- `create_application`: Completed. Created MCP Validation Role, application ID 6,
  company ID 3, with default status `saved`.
- Application UI/database verification: Completed. The created application was
  visible and verified in the CareerPilot frontend.
- Token cleanup: Completed. The demonstration session was closed and the JWT was removed
  from the PowerShell environment.
- Working Windows registration command:
  `cmd.exe /c "copilot mcp add careerpilot -- .\.venv\Scripts\python.exe -m app.mcp_server"`
- Known MCP client limitation: Direct PowerShell MCP registration failed due to argument
  parsing; the `cmd.exe /c` form worked.

## Task Group 5 Demonstration Prompts

Sanitized prompts used from Copilot CLI:

1. "Use CareerPilot MCP to list all of my applications."
2. "Use CareerPilot MCP to show my scheduled interviews in the next seven days."
3. "Use CareerPilot MCP to create an application for my owned company ID 3,
   with job title MCP Validation Role."

Sanitized results:

- The application list included Junior Software Engineer (application ID 3,
  company ID 3).
- The first upcoming-interview call returned no rows. After a Technical interview
  was scheduled, a later call returned interview ID 4.
- The write call created application ID 6 for company ID 3 with status `saved`.
- The frontend verification confirmed the created application.

No JWT, database credential, password, or private user data was committed or
included in the demonstration record.

## Documentation and Security Review

Verify:

- README setup lists the stdio launch command and placeholder token.
- README lists the MCP tools and Copilot CLI connection instructions.
- No real JWT or database credential is committed.
- No real `.env` file or credential value is introduced.
- No REST, frontend, RAG, n8n, Terraform, deployment, or out-of-scope change is included.
- The implementation does not change the database schema.
