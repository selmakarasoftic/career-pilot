from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import get_db
from app.main import app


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
