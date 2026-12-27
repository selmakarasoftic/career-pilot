# career-pilot

CareerPilot is an AI-powered career management platform for tracking job applications,
interviews, and career opportunities. The project is developed using Spec-Driven Development.

## Technology Stack

- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Frontend: React and Vite
- Frontend state: Zustand
- Database: PostgreSQL 17
- Backend tests: Pytest

## Repository Structure

```text
backend/  # FastAPI application
frontend/ # React/Vite application
specs/    # Constitution and feature specifications
```

## Local PostgreSQL 17 Setup

1. Start PostgreSQL 17 locally and open pgAdmin.
2. Connect to the local PostgreSQL 17 server.
3. Create an empty database named `careerpilot`.
4. In PowerShell, copy the backend environment example:

```powershell
Copy-Item backend/.env.example backend/.env
```

5. Update `backend/.env` locally with your PostgreSQL username and password.
   Use this connection format with the local database name:

```text
postgresql+psycopg://<username>:<password>@localhost:5432/careerpilot
```

Never commit `backend/.env` or add real credentials to this README or `.env.example`.

Verify that the actual environment file is ignored:

```powershell
git check-ignore -v backend/.env
```

## Authentication Setup

Phase 3 uses JWT bearer authentication. Configure these placeholders only in
the local `backend/.env` file:

```text
JWT_SECRET_KEY=<local-development-secret>
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_MINUTES=30
CORS_ORIGINS=http://localhost:5173
```

Use the local placeholder names in `backend/.env.example`; never commit a real
JWT signing secret. Registration accepts an email and a password of at least
8 characters. Login and protected account requests use:

```text
Authorization: Bearer <access-token>
```

Logout is stateless: the backend confirms the authenticated request and the
frontend removes the stored token. There is no refresh-token or server-side
token-revocation behavior.

## Backend Setup

From the repository root in Windows PowerShell:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location backend
./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Do not use real credentials in setup commands or documentation examples.

Verify the public health endpoint in a separate PowerShell window:

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

Expected response:

- HTTP status: `200`
- Body: `{"status":"ok"}`

## Backend Tests

From the repository root:

```powershell
Set-Location backend
./.venv/Scripts/python.exe -m pytest
Set-Location ..
```

## RAG Ask Feature

The authenticated **Ask** page answers questions using the current user's job application
descriptions and personal notes. It searches `applications.description` and
`personal_notes.content` with PostgreSQL full-text search and returns up to five ranked
source excerpts with each answer. No vector extension, separate vector store, or RAG
tables are used.

Configure the Groq provider in the local `backend/.env` file:

```text
GROQ_API_KEY=<your-groq-api-key>
GROQ_MODEL=openai/gpt-oss-20b
```

`GROQ_MODEL` is configurable. Keep the API key on the backend only; it is never sent to
the browser, committed, or included in logs. The checked-in `backend/.env.example`
contains placeholders only.

**Data sent to Groq:** for a question with matching sources, the backend sends the
question and retrieved excerpts, along with source type and record/application
identifiers and the application title, to Groq for answer generation. It does not send
the full database or unrelated records. A question with no matching sources does not
call Groq. Job descriptions describe employer requirements, not confirmed candidate
experience; personal notes may be unverified. Avoid asking about sensitive notes unless
you intend their matching excerpts to be sent to Groq.

The endpoint is `POST /api/rag/ask` and requires the usual CareerPilot bearer token. The
frontend uses this endpoint through `frontend/src/services/api.js`. Answers and source
excerpts are displayed as text. Provider configuration errors return HTTP `503`, and
Groq failures return HTTP `502`; the page displays these as errors.

Run the focused retrieval and ask API tests from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rag_retrieval.py tests/test_rag_api.py
```

## CareerPilot MCP Server

The Phase 7 MCP server exposes exactly these tools:

- `list_applications` - lists applications owned by the authenticated CareerPilot user,
  with optional `company_id` and `status_code` filters.
- `get_upcoming_interviews` - lists the authenticated user's scheduled interviews
  in the next seven days.
- `create_application` - creates an application for the authenticated user using the
  existing application validation rules.

The MCP server uses stdio transport. It reads a CareerPilot JWT from
`CAREERPILOT_MCP_ACCESS_TOKEN`; the token is never passed as a tool argument.
The MCP process validates the token and resolves the user for every tool call.

From the repository root, open a PowerShell window and set the token only in that
process environment:

```powershell
$env:CAREERPILOT_MCP_ACCESS_TOKEN = "<fresh-CareerPilot-login-token>"
Set-Location backend
cmd.exe /c "copilot mcp add careerpilot -- .\.venv\Scripts\python.exe -m app.mcp_server"
copilot mcp list
```

The `cmd.exe /c` form is the working Windows registration command for this repository.
Direct PowerShell registration can fail because of MCP argument parsing.

Do not place the real token in this README, `.env.example`, source files, MCP config
files committed to the repository, or shell history when avoidable.

Keep the same PowerShell session open, verify the server with
`copilot mcp get careerpilot`, and start Copilot CLI from `backend/`:

```powershell
copilot
```

Demonstrate the tools with prompts such as:

```text
Use CareerPilot MCP to list all of my applications.
Use CareerPilot MCP to show my scheduled interviews in the next seven days.
Use CareerPilot MCP to create an application for my owned company ID <company-id>,
with job title "MCP Validation Role".
```

Use controlled test data. Verify that a created application appears in CareerPilot
and belongs to the token-authenticated user. Remove the token from the process
environment when the demonstration is complete:

```powershell
Remove-Item Env:CAREERPILOT_MCP_ACCESS_TOKEN
```

## Frontend Setup

## Database Schema Commands

PostgreSQL-backed migrations, seed data, and tests use the disposable
`careerpilot_test` database. Provision that database separately and set
`TEST_DATABASE_URL` in `backend/.env` to a local connection using
`careerpilot_test`.

Normal application upgrades use the configured application database:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Destructive migration validation remains restricted to `careerpilot_test`.

From `backend/`:

```powershell
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
.\.venv\Scripts\python.exe -m alembic -x target=test downgrade -1
.\.venv\Scripts\python.exe -m alembic -x target=test upgrade head
.\.venv\Scripts\python.exe scripts/seed_database.py --target test
.\.venv\Scripts\python.exe -m pytest
```

The seed command is repeatable and non-destructive. Use `--target test` for
`careerpilot_test` or `--target app` only after verifying `DATABASE_URL`
targets `careerpilot`.

After migrating `careerpilot_test`, provision the dedicated n8n reminder login
by supplying its password out-of-band through the process environment:

```powershell
$env:N8N_REMINDER_ROLE_PASSWORD = "<out-of-band placeholder>"
.\.venv\Scripts\python.exe scripts/provision_n8n_reminder_role.py --target test
Remove-Item Env:N8N_REMINDER_ROLE_PASSWORD
```

Do not commit or print the reminder-role password.

## n8n Interview Reminder Setup

The exported workflow is at `automations/interview-reminders.json`. It uses the
existing `upcoming_interview_reminders` PostgreSQL view and runs once daily.

1. Start n8n locally and import `automations/interview-reminders.json`.
2. Configure a local PostgreSQL n8n credential for the dedicated reminder login.
   Use placeholders outside the exported workflow:

```text
Host: <postgres-host>
Port: <postgres-port>
Database: <database-name>
User: <n8n-reminder-login>
Password: <out-of-band password>
```

3. Configure a local Gmail OAuth2 credential in n8n. Never export or commit OAuth
   credentials or access tokens.
4. Keep the Schedule Trigger active for the configured 08:00 Europe/Sarajevo daily run.
   n8n must remain running for scheduled executions to occur.
5. The PostgreSQL node queries only `public.upcoming_interview_reminders` and selects
   interviews scheduled more than now and no later than 24 hours ahead.
6. The Gmail node sends to `{{ $json.recipient_email }}`. It does not use a hardcoded
   test recipient.

The workflow was successfully executed manually in the local n8n browser UI.
All three nodes completed successfully, and a controlled email delivery test
received the reminder. The committed JSON contains credential references only,
not live database or email credentials.

During Phase 9 deployment, validate the workflow against the deployed database and
configure the production PostgreSQL and Gmail credentials there. The local setup does
not establish availability or connectivity for a deployed database.

Copy the frontend environment example:

```powershell
Copy-Item frontend/.env.example frontend/.env
```

The frontend environment variable is:

```text
VITE_API_BASE_URL=http://localhost:8000
```

Install and start the frontend from the repository root:

```powershell
Set-Location frontend
npm install
npm run dev -- --host 127.0.0.1
```

Vite starts at `http://127.0.0.1:5173` by default. The frontend contains only the minimal
React/Vite skeleton and performs a health request through `src/services/api.js`.

Build the frontend production bundle:

```powershell
npm run build
```

No frontend lint script is currently configured.

## Environment Files

- `backend/.env.example` is a tracked placeholder example.
- `frontend/.env.example` is a tracked placeholder example.
- Local `backend/.env` and `frontend/.env` files are ignored by Git.
- Never place real passwords or API keys in tracked environment examples or documentation.

Verify ignored local environment files:

```powershell
git check-ignore -v backend/.env frontend/.env
```

## Constitution and Specifications

- Mission: `specs/mission.md`
- Technology stack: `specs/tech-stack.md`
- Roadmap: `specs/roadmap.md`
- Repository Skeleton phase: `specs/2026-12-24-repo-skeleton/`
