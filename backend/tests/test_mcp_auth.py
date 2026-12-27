from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.mcp_auth import MCPAuthenticationError, resolve_mcp_user
from app.models import User
from app.security import create_access_token


@pytest.fixture
def jwt_secret(monkeypatch: pytest.MonkeyPatch) -> str:
    secret = "test-only-jwt-secret-32-characters!"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)
    return secret


@pytest.fixture
def auth_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def db(auth_engine):
    TestSession = sessionmaker(bind=auth_engine, expire_on_commit=False)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        with auth_engine.begin() as connection:
            connection.execute(
                text("DELETE FROM users WHERE email LIKE 'mcp-auth-%'")
            )


def test_missing_mcp_token_is_rejected(
    db,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CAREERPILOT_MCP_ACCESS_TOKEN", raising=False)

    with pytest.raises(MCPAuthenticationError, match="missing"):
        resolve_mcp_user(db)


def test_invalid_mcp_token_is_rejected(
    db,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CAREERPILOT_MCP_ACCESS_TOKEN", "not-a-jwt")

    with pytest.raises(MCPAuthenticationError, match="invalid or expired"):
        resolve_mcp_user(db)


def test_expired_mcp_token_is_rejected(
    db,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    token = create_access_token("42", expires_delta=timedelta(seconds=-1))
    monkeypatch.setenv("CAREERPILOT_MCP_ACCESS_TOKEN", token)

    with pytest.raises(MCPAuthenticationError, match="invalid or expired"):
        resolve_mcp_user(db)


def test_valid_mcp_token_resolves_authenticated_user(
    db,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = User(
        email=f"mcp-auth-{uuid4()}@example.test",
        password_hash=None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    monkeypatch.setenv(
        "CAREERPILOT_MCP_ACCESS_TOKEN",
        create_access_token(str(user.id)),
    )

    resolved = resolve_mcp_user(db)

    assert resolved.id == user.id
    assert resolved.email == user.email


def test_deleted_user_is_rejected_on_each_resolution(
    db,
    auth_engine,
    jwt_secret: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = User(
        email=f"mcp-auth-{uuid4()}@example.test",
        password_hash=None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    monkeypatch.setenv(
        "CAREERPILOT_MCP_ACCESS_TOKEN",
        create_access_token(str(user.id)),
    )

    assert resolve_mcp_user(db).id == user.id

    db.delete(user)
    db.commit()

    with pytest.raises(MCPAuthenticationError, match="does not resolve"):
        resolve_mcp_user(db)
