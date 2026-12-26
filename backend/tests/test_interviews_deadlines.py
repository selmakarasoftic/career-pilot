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
def events_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(events_engine, jwt_secret: str):
    test_session = sessionmaker(bind=events_engine, expire_on_commit=False)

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
    with events_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'event-owner-%'"
                " OR email LIKE 'event-other-%'"
            )
        )


def register_user(client: TestClient, prefix: str) -> dict:
    response = client.post(
        "/api/auth/register",
        json={
            "email": f"{prefix}-{uuid4()}@example.test",
            "password": "minimum8",
        },
    )
    assert response.status_code == 201
    return response.json()


def auth_headers(auth: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {auth['access_token']}"}


def create_application(client: TestClient, headers: dict) -> dict:
    company = client.post(
        "/api/companies",
        json={"name": f"Event company {uuid4()}"},
        headers=headers,
    )
    assert company.status_code == 201
    application = client.post(
        "/api/applications",
        json={"company_id": company.json()["id"], "job_title": "Event role"},
        headers=headers,
    )
    assert application.status_code == 201
    return application.json()


def test_interview_crud_and_application_ownership(client):
    owner = register_user(client, "event-owner")
    other = register_user(client, "event-other")
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    application = create_application(client, owner_headers)

    created = client.post(
        "/api/interviews",
        json={
            "application_id": application["id"],
            "scheduled_at": "2030-01-15T15:00:00+00:00",
            "interview_type": "Technical",
        },
        headers=owner_headers,
    )
    assert created.status_code == 201
    interview_id = created.json()["id"]
    assert created.json()["status"] == "scheduled"

    assert client.get(
        f"/api/interviews/{interview_id}",
        headers=owner_headers,
    ).status_code == 200
    assert len(client.get("/api/interviews", headers=owner_headers).json()) == 1
    assert client.put(
        f"/api/interviews/{interview_id}",
        json={"status": "completed"},
        headers=owner_headers,
    ).json()["status"] == "completed"

    for response in (
        client.get(f"/api/interviews/{interview_id}", headers=other_headers),
        client.put(
            f"/api/interviews/{interview_id}",
            json={"status": "cancelled"},
            headers=other_headers,
        ),
        client.delete(f"/api/interviews/{interview_id}", headers=other_headers),
    ):
        assert response.status_code == 404
    assert client.get("/api/interviews", headers=other_headers).json() == []

    assert client.delete(
        f"/api/interviews/{interview_id}",
        headers=owner_headers,
    ).status_code == 204


def test_interview_rejects_foreign_or_null_application_id(client):
    owner = register_user(client, "event-owner")
    other = register_user(client, "event-other")
    owner_headers = auth_headers(owner)
    other_application = create_application(client, auth_headers(other))

    response = client.post(
        "/api/interviews",
        json={
            "application_id": other_application["id"],
            "scheduled_at": "2030-01-15T15:00:00+00:00",
        },
        headers=owner_headers,
    )
    assert response.status_code == 404

    own_application = create_application(client, owner_headers)
    created = client.post(
        "/api/interviews",
        json={
            "application_id": own_application["id"],
            "scheduled_at": "2030-01-15T15:00:00+00:00",
        },
        headers=owner_headers,
    )
    invalid_update = client.put(
        f"/api/interviews/{created.json()['id']}",
        json={"application_id": None},
        headers=owner_headers,
    )
    assert invalid_update.status_code == 422


def test_deadline_crud_and_application_ownership(client):
    owner = register_user(client, "event-owner")
    other = register_user(client, "event-other")
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    application = create_application(client, owner_headers)

    created = client.post(
        "/api/deadlines",
        json={
            "application_id": application["id"],
            "title": "Submit application",
            "due_at": "2030-01-10T17:00:00+00:00",
            "description": "Prepare final materials",
        },
        headers=owner_headers,
    )
    assert created.status_code == 201
    deadline_id = created.json()["id"]

    assert client.get(
        f"/api/deadlines/{deadline_id}",
        headers=owner_headers,
    ).status_code == 200
    assert len(client.get("/api/deadlines", headers=owner_headers).json()) == 1
    updated = client.put(
        f"/api/deadlines/{deadline_id}",
        json={"title": "Updated deadline"},
        headers=owner_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated deadline"

    for response in (
        client.get(f"/api/deadlines/{deadline_id}", headers=other_headers),
        client.put(
            f"/api/deadlines/{deadline_id}",
            json={"title": "Unauthorized change"},
            headers=other_headers,
        ),
        client.delete(f"/api/deadlines/{deadline_id}", headers=other_headers),
    ):
        assert response.status_code == 404
    assert client.get("/api/deadlines", headers=other_headers).json() == []

    assert client.delete(
        f"/api/deadlines/{deadline_id}",
        headers=owner_headers,
    ).status_code == 204


def test_deadline_rejects_foreign_or_null_application_id(client):
    owner = register_user(client, "event-owner")
    other = register_user(client, "event-other")
    owner_headers = auth_headers(owner)
    other_application = create_application(client, auth_headers(other))

    response = client.post(
        "/api/deadlines",
        json={
            "application_id": other_application["id"],
            "title": "Invalid deadline",
            "due_at": "2030-01-10T17:00:00+00:00",
        },
        headers=owner_headers,
    )
    assert response.status_code == 404

    own_application = create_application(client, owner_headers)
    created = client.post(
        "/api/deadlines",
        json={
            "application_id": own_application["id"],
            "title": "Valid deadline",
            "due_at": "2030-01-10T17:00:00+00:00",
        },
        headers=owner_headers,
    )
    invalid_update = client.put(
        f"/api/deadlines/{created.json()['id']}",
        json={"application_id": None},
        headers=owner_headers,
    )
    assert invalid_update.status_code == 422
