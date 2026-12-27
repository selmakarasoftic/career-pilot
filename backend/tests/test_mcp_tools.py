import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from mcp.shared.memory import create_connected_server_and_client_session
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models import Application, Company, Interview, User
from app.security import create_access_token
import app.mcp_server as mcp_server


@pytest.fixture
def jwt_secret(monkeypatch: pytest.MonkeyPatch) -> str:
    secret = "test-only-jwt-secret-32-characters!"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)
    return secret


@pytest.fixture
def tool_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def tool_session(tool_engine, monkeypatch: pytest.MonkeyPatch):
    TestSession = sessionmaker(bind=tool_engine, expire_on_commit=False)
    monkeypatch.setattr(mcp_server, "SessionLocal", TestSession)
    yield TestSession
    with tool_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'mcp-tool-owner-%'"
                " OR email LIKE 'mcp-tool-other-%'"
            )
        )


def set_token(monkeypatch: pytest.MonkeyPatch, user: User) -> None:
    monkeypatch.setenv(
        "CAREERPILOT_MCP_ACCESS_TOKEN",
        create_access_token(str(user.id)),
    )


def test_list_applications_is_user_scoped_and_supports_filters(
    tool_session,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with tool_session.begin() as db:
        owner = User(email=f"mcp-tool-owner-{uuid4()}@example.test")
        other = User(email=f"mcp-tool-other-{uuid4()}@example.test")
        db.add_all([owner, other])
        db.flush()
        owner_company = Company(user_id=owner.id, name=f"Owner {uuid4()}")
        other_company = Company(user_id=other.id, name=f"Other {uuid4()}")
        db.add_all([owner_company, other_company])
        db.flush()
        owner_application = Application(
            user_id=owner.id,
            company_id=owner_company.id,
            status_code="applied",
            job_title="Owner Role",
        )
        other_application = Application(
            user_id=other.id,
            company_id=other_company.id,
            status_code="saved",
            job_title="Other Role",
        )
        db.add_all([owner_application, other_application])
        db.flush()

        owner_id = owner.id
        owner_company_id = owner_company.id
        other_company_id = other_company.id

    set_token(monkeypatch, User(id=owner_id))

    listed = mcp_server.list_applications()
    filtered = mcp_server.list_applications(
        company_id=owner_company_id,
        status_code="applied",
    )

    assert [item["job_title"] for item in listed] == ["Owner Role"]
    assert [item["job_title"] for item in filtered] == ["Owner Role"]
    with pytest.raises(ToolError, match="Resource not found"):
        mcp_server.list_applications(company_id=other_company_id)


def test_get_upcoming_interviews_is_user_scoped_and_seven_day_limited(
    tool_session,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    now = datetime.now(timezone.utc)
    with tool_session.begin() as db:
        owner = User(email=f"mcp-tool-owner-{uuid4()}@example.test")
        other = User(email=f"mcp-tool-other-{uuid4()}@example.test")
        db.add_all([owner, other])
        db.flush()
        owner_company = Company(user_id=owner.id, name=f"Owner {uuid4()}")
        other_company = Company(user_id=other.id, name=f"Other {uuid4()}")
        db.add_all([owner_company, other_company])
        db.flush()
        owner_application = Application(
            user_id=owner.id,
            company_id=owner_company.id,
            job_title="Owner Interview Role",
        )
        other_application = Application(
            user_id=other.id,
            company_id=other_company.id,
            job_title="Other Interview Role",
        )
        db.add_all([owner_application, other_application])
        db.flush()
        db.add_all(
            [
                Interview(
                    user_id=owner.id,
                    application_id=owner_application.id,
                    scheduled_at=now + timedelta(days=2),
                    status="scheduled",
                    interview_type="Technical",
                ),
                Interview(
                    user_id=owner.id,
                    application_id=owner_application.id,
                    scheduled_at=now - timedelta(hours=1),
                    status="scheduled",
                ),
                Interview(
                    user_id=owner.id,
                    application_id=owner_application.id,
                    scheduled_at=now + timedelta(days=8),
                    status="scheduled",
                ),
                Interview(
                    user_id=owner.id,
                    application_id=owner_application.id,
                    scheduled_at=now + timedelta(days=1),
                    status="completed",
                ),
                Interview(
                    user_id=owner.id,
                    application_id=owner_application.id,
                    scheduled_at=now + timedelta(days=3),
                    status="cancelled",
                ),
                Interview(
                    user_id=other.id,
                    application_id=other_application.id,
                    scheduled_at=now + timedelta(days=1),
                    status="scheduled",
                ),
            ]
        )
        owner_id = owner.id

    set_token(monkeypatch, User(id=owner_id))

    upcoming = mcp_server.get_upcoming_interviews()

    assert len(upcoming) == 1
    assert upcoming[0]["job_title"] == "Owner Interview Role"
    assert upcoming[0]["interview_type"] == "Technical"
    assert upcoming[0]["company_name"].startswith("Owner ")


def test_sdk_in_memory_discovery_and_invocation(
    tool_session,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with tool_session.begin() as db:
        owner = User(email=f"mcp-tool-owner-{uuid4()}@example.test")
        db.add(owner)
        db.flush()
        owner_id = owner.id

    set_token(monkeypatch, User(id=owner_id))

    async def verify() -> None:
        async with create_connected_server_and_client_session(mcp_server.mcp) as client:
            discovered = await client.list_tools()
            names = {tool.name for tool in discovered.tools}

            assert names == {
                "list_applications",
                "get_upcoming_interviews",
                "create_application",
            }

            result = await client.call_tool("list_applications", {})
            assert result.isError is not True

    asyncio.run(verify())


def test_create_application_reuses_schema_and_preserves_owner(
    tool_session,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with tool_session.begin() as db:
        owner = User(email=f"mcp-tool-owner-{uuid4()}@example.test")
        other = User(email=f"mcp-tool-other-{uuid4()}@example.test")
        db.add_all([owner, other])
        db.flush()
        owner_company = Company(user_id=owner.id, name=f"Owner {uuid4()}")
        other_company = Company(user_id=other.id, name=f"Other {uuid4()}")
        db.add_all([owner_company, other_company])
        db.flush()
        owner_id = owner.id
        owner_company_id = owner_company.id
        other_company_id = other_company.id

    set_token(monkeypatch, User(id=owner_id))

    created = mcp_server.create_application(
        company_id=owner_company_id,
        job_title="New MCP Role",
    )

    assert created["status_code"] == "saved"
    assert created["job_title"] == "New MCP Role"
    assert created["company_id"] == owner_company_id
    with tool_session() as db:
        persisted = db.scalar(
            select(Application).where(Application.id == created["id"])
        )
        assert persisted is not None
        assert persisted.user_id == owner_id
        assert persisted.company_id == owner_company_id

    with pytest.raises(ToolError, match="Resource not found"):
        mcp_server.create_application(
            company_id=other_company_id,
            job_title="Invalid Role",
        )
    with pytest.raises(ToolError, match="Invalid application data"):
        mcp_server.create_application(
            company_id=owner_company_id,
            job_title="",
        )
    with pytest.raises(ToolError, match="Invalid application status"):
        mcp_server.create_application(
            company_id=owner_company_id,
            job_title="Invalid Status Role",
            status_code="unknown",  # type: ignore[arg-type]
        )
    with pytest.raises(ToolError, match="Invalid application status"):
        mcp_server.list_applications(status_code="unknown")  # type: ignore[arg-type]


def test_all_tools_reject_a_missing_mcp_token(
    tool_session,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CAREERPILOT_MCP_ACCESS_TOKEN", raising=False)

    for tool_call in (
        lambda: mcp_server.list_applications(),
        lambda: mcp_server.get_upcoming_interviews(),
        lambda: mcp_server.create_application(
            company_id=1,
            job_title="No Auth Role",
        ),
    ):
        with pytest.raises(ToolError, match="missing"):
            tool_call()
