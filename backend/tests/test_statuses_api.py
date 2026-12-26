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
def status_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(status_engine, jwt_secret: str):
    test_session = sessionmaker(bind=status_engine, expire_on_commit=False)

    def override_get_db():
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    with status_engine.begin() as connection:
        connection.execute(
            text("DELETE FROM users WHERE email LIKE 'status-api-%'")
        )


def test_status_lookup_requires_authentication(client):
    response = client.get("/api/statuses")

    assert response.status_code == 401


def test_status_lookup_returns_fixed_values_in_display_order(client):
    registration = client.post(
        "/api/auth/register",
        json={
            "email": f"status-api-{uuid4()}@example.test",
            "password": "minimum8",
        },
    )
    assert registration.status_code == 201

    response = client.get(
        "/api/statuses",
        headers={
            "Authorization": f"Bearer {registration.json()['access_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json() == [
        {"code": "saved", "label": "Saved", "display_order": 1},
        {"code": "applied", "label": "Applied", "display_order": 2},
        {"code": "interviewing", "label": "Interviewing", "display_order": 3},
        {
            "code": "offer_received",
            "label": "Offer Received",
            "display_order": 4,
        },
        {"code": "rejected", "label": "Rejected", "display_order": 5},
        {"code": "withdrawn", "label": "Withdrawn", "display_order": 6},
    ]


def test_status_lookup_has_no_mutation_routes(client):
    for method in ("post", "put", "delete"):
        response = client.request(
            method.upper(),
            "/api/statuses",
            json={"code": "custom", "label": "Custom", "display_order": 7},
        )
        assert response.status_code == 405
