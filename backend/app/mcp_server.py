from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from typing import Iterator, Literal

from fastapi import HTTPException
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from pydantic import ValidationError
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.application_service import (
    ApplicationStatusCode,
    create_application as create_owned_application,
    list_applications as list_owned_applications,
)
from app.database import SessionLocal
from app.mcp_auth import MCPAuthenticationError, resolve_mcp_user
from app.models import Application, Company, Interview
from app.schemas import ApplicationCreate, ApplicationResponse


mcp = FastMCP("CareerPilot")


@contextmanager
def _mcp_session() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _resolve_user_or_raise(db: Session):
    try:
        return resolve_mcp_user(db)
    except MCPAuthenticationError as error:
        raise ToolError(str(error)) from None


def _application_dict(application: Application) -> dict:
    return ApplicationResponse.model_validate(application).model_dump(mode="json")


def _validate_status_code(
    status_code: ApplicationStatusCode | None,
) -> None:
    if status_code is None:
        return
    if status_code not in {
        "saved",
        "applied",
        "interviewing",
        "offer_received",
        "rejected",
        "withdrawn",
    }:
        raise ToolError("Invalid application status")


@mcp.tool()
def list_applications(
    company_id: int | None = None,
    status_code: ApplicationStatusCode | None = None,
) -> list[dict]:
    """List applications owned by the authenticated CareerPilot user."""
    _validate_status_code(status_code)
    with _mcp_session() as db:
        user = _resolve_user_or_raise(db)
        try:
            applications = list_owned_applications(
                db,
                user.id,
                company_id,
                status_code,
            )
        except HTTPException as error:
            raise ToolError(str(error.detail)) from None
        return [_application_dict(application) for application in applications]


@mcp.tool()
def get_upcoming_interviews() -> list[dict]:
    """List scheduled interviews owned by the user in the next seven days."""
    with _mcp_session() as db:
        user = _resolve_user_or_raise(db)
        now = datetime.now(timezone.utc)
        horizon = now + timedelta(days=7)
        rows = db.execute(
            select(Interview, Application, Company)
            .join(
                Application,
                and_(
                    Application.id == Interview.application_id,
                    Application.user_id == user.id,
                ),
            )
            .join(
                Company,
                and_(
                    Company.id == Application.company_id,
                    Company.user_id == user.id,
                ),
            )
            .where(
                Interview.user_id == user.id,
                Interview.status == "scheduled",
                Interview.scheduled_at >= now,
                Interview.scheduled_at <= horizon,
            )
            .order_by(Interview.scheduled_at, Interview.id)
        ).all()

        return [
            {
                "id": interview.id,
                "application_id": interview.application_id,
                "scheduled_at": interview.scheduled_at.isoformat(),
                "status": interview.status,
                "interview_type": interview.interview_type,
                "location": interview.location,
                "meeting_url": interview.meeting_url,
                "job_title": application.job_title,
                "company_id": company.id,
                "company_name": company.name,
            }
            for interview, application, company in rows
        ]


@mcp.tool()
def create_application(
    company_id: int,
    job_title: str,
    status_code: ApplicationStatusCode = "saved",
    job_url: str | None = None,
    description: str | None = None,
    applied_at: date | None = None,
) -> dict:
    """Create an application owned by the authenticated CareerPilot user."""
    _validate_status_code(status_code)
    try:
        payload = ApplicationCreate(
            company_id=company_id,
            status_code=status_code,
            job_title=job_title,
            job_url=job_url,
            description=description,
            applied_at=applied_at,
        )
    except ValidationError as error:
        raise ToolError("Invalid application data") from error

    with _mcp_session() as db:
        user = _resolve_user_or_raise(db)
        try:
            application = create_owned_application(db, payload, user.id)
        except HTTPException as error:
            raise ToolError(str(error.detail)) from None
        return _application_dict(application)


if __name__ == "__main__":
    mcp.run(transport="stdio")
