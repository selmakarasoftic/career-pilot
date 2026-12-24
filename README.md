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

## Backend Setup

From the repository root in Windows PowerShell:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location backend
./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Do not use real credentials in setup commands or documentation examples.

## Constitution and Specifications

- Mission: `specs/mission.md`
- Technology stack: `specs/tech-stack.md`
- Roadmap: `specs/roadmap.md`
- Repository Skeleton phase: `specs/2026-12-24-repo-skeleton/`
