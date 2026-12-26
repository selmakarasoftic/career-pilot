from uuid import uuid4
from datetime import datetime, timedelta, timezone

import pytest
import jwt
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import get_db
from app.main import app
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
def client(auth_engine, jwt_secret: str):
    TestSession = sessionmaker(bind=auth_engine, expire_on_commit=False)

    def override_get_db():
        session = TestSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    with auth_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'registered-%'"
                " OR email LIKE 'duplicate-%'"
                " OR email LIKE 'login-%'"
                " OR email LIKE 'logout-%'"
                " OR email LIKE 'account-%'"
            )
        )


def test_register_creates_user_and_returns_token_without_password(client):
    email = f"registered-{uuid4()}@example.test"

    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == email
    assert isinstance(body["id"], int)
    assert isinstance(body["access_token"], str)
    assert "password" not in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    email = f"duplicate-{uuid4()}@example.test"
    first = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )
    second = client.post(
        "/api/auth/register",
        json={"email": email.upper(), "password": "minimum8"},
    )

    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.parametrize(
    ("payload", "expected_status"),
    [
        ({"email": "malformed", "password": "minimum8"}, 422),
        ({"email": "short@example.test", "password": "1234567"}, 422),
    ],
)
def test_register_validates_email_and_password(client, payload, expected_status):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == expected_status
    response_text = response.text.lower()
    assert "password_hash" not in response_text
    assert payload["password"] not in response_text


def test_validation_errors_do_not_echo_password_values(client):
    password = "short-password"
    email = "malformed"

    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )

    assert response.status_code == 422
    assert password not in response.text
    assert '"password"' not in response.text
    assert "password_hash" not in response.text


def test_login_succeeds_with_registered_credentials(client):
    email = f"login-{uuid4()}@example.test"
    registration = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )

    response = client.post(
        "/api/auth/login",
        json={"email": email.upper(), "password": "minimum8"},
    )

    assert registration.status_code == 201
    assert response.status_code == 200
    assert response.json()["email"] == email
    assert isinstance(response.json()["access_token"], str)
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_login_rejects_invalid_credentials_without_disclosure(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "missing@example.test", "password": "minimum8"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


def test_login_rejects_wrong_password(client):
    email = f"login-{uuid4()}@example.test"
    registration = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )

    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "wrong-pass"},
    )

    assert registration.status_code == 201
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


@pytest.mark.parametrize(
    "email",
    ["seed-alex@example.test", "seed-jordan@example.test"],
)
def test_seed_users_without_password_hashes_cannot_login(client, email):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "minimum8"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


def test_me_requires_valid_token(client):
    missing = client.get("/api/auth/me")
    invalid = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert missing.status_code == 401
    assert invalid.status_code == 401


def test_me_rejects_expired_token(client):
    token = create_access_token("42", expires_delta=timedelta(seconds=-1))

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_me_returns_only_authenticated_identity(client):
    email = f"login-{uuid4()}@example.test"
    registration = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )
    token = registration.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": registration.json()["id"],
        "email": email,
    }


def test_user_token_cannot_select_another_identity(client):
    first = client.post(
        "/api/auth/register",
        json={"email": f"account-first-{uuid4()}@example.test", "password": "minimum8"},
    )
    second = client.post(
        "/api/auth/register",
        json={"email": f"account-second-{uuid4()}@example.test", "password": "minimum8"},
    )

    first_response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {first.json()['access_token']}"},
    )

    assert first_response.status_code == 200
    assert first_response.json()["id"] == first.json()["id"]
    assert first_response.json()["id"] != second.json()["id"]


def test_me_rejects_token_for_deleted_user(client, auth_engine):
    registration = client.post(
        "/api/auth/register",
        json={
            "email": f"account-deleted-{uuid4()}@example.test",
            "password": "minimum8",
        },
    )
    user_id = registration.json()["id"]
    token = registration.json()["access_token"]

    with auth_engine.begin() as connection:
        connection.execute(
            text("DELETE FROM users WHERE id = :user_id"),
            {"user_id": user_id},
        )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_me_rejects_signed_token_without_sub_or_exp(client):
    from app.config import settings

    missing_sub = jwt.encode(
        {"exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    missing_exp = jwt.encode(
        {"sub": "42"},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    for token in (missing_sub, missing_exp):
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 401


def test_logout_succeeds_only_with_valid_token(client):
    email = f"logout-{uuid4()}@example.test"
    registration = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )
    token = registration.json()["access_token"]

    authenticated = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    missing = client.post("/api/auth/logout")

    assert authenticated.status_code == 200
    assert "password" not in authenticated.json()
    assert "password_hash" not in authenticated.json()
    assert missing.status_code == 401


def test_health_remains_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
