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
def note_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(note_engine, jwt_secret: str):
    test_session = sessionmaker(bind=note_engine, expire_on_commit=False)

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
    with note_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'note-owner-%'"
                " OR email LIKE 'note-other-%'"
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
        json={"name": f"Note company {uuid4()}"},
        headers=headers,
    )
    assert company.status_code == 201
    application = client.post(
        "/api/applications",
        json={"company_id": company.json()["id"], "job_title": "Note role"},
        headers=headers,
    )
    assert application.status_code == 201
    return application.json()


def test_note_crud_and_application_ownership(client):
    owner = register_user(client, "note-owner")
    other = register_user(client, "note-other")
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    application = create_application(client, owner_headers)

    created = client.post(
        "/api/notes",
        json={
            "application_id": application["id"],
            "content": "Prepare examples for interview.",
        },
        headers=owner_headers,
    )
    assert created.status_code == 201
    note_id = created.json()["id"]
    assert "user_id" not in created.json()

    assert client.get(
        f"/api/notes/{note_id}",
        headers=owner_headers,
    ).status_code == 200
    assert len(client.get("/api/notes", headers=owner_headers).json()) == 1
    updated = client.put(
        f"/api/notes/{note_id}",
        json={"content": "Review prepared examples."},
        headers=owner_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["content"] == "Review prepared examples."

    for response in (
        client.get(f"/api/notes/{note_id}", headers=other_headers),
        client.put(
            f"/api/notes/{note_id}",
            json={"content": "Unauthorized edit"},
            headers=other_headers,
        ),
        client.delete(f"/api/notes/{note_id}", headers=other_headers),
    ):
        assert response.status_code == 404
    assert client.get("/api/notes", headers=other_headers).json() == []

    assert client.delete(
        f"/api/notes/{note_id}",
        headers=owner_headers,
    ).status_code == 204


def test_note_rejects_foreign_or_null_application_id(client):
    owner = register_user(client, "note-owner")
    other = register_user(client, "note-other")
    owner_headers = auth_headers(owner)
    other_application = create_application(client, auth_headers(other))

    response = client.post(
        "/api/notes",
        json={
            "application_id": other_application["id"],
            "content": "Not allowed",
        },
        headers=owner_headers,
    )
    assert response.status_code == 404

    own_application = create_application(client, owner_headers)
    created = client.post(
        "/api/notes",
        json={
            "application_id": own_application["id"],
            "content": "Allowed",
        },
        headers=owner_headers,
    )
    invalid_update = client.put(
        f"/api/notes/{created.json()['id']}",
        json={"application_id": None},
        headers=owner_headers,
    )
    assert invalid_update.status_code == 422
