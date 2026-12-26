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
def skill_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(skill_engine, jwt_secret: str):
    test_session = sessionmaker(bind=skill_engine, expire_on_commit=False)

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
    with skill_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'skill-owner-%'"
                " OR email LIKE 'skill-other-%'"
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


def headers(auth: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {auth['access_token']}"}


def create_application(client: TestClient, auth_headers: dict) -> dict:
    company = client.post(
        "/api/companies",
        json={"name": f"Skill company {uuid4()}"},
        headers=auth_headers,
    )
    assert company.status_code == 201
    application = client.post(
        "/api/applications",
        json={"company_id": company.json()["id"], "job_title": "Skill role"},
        headers=auth_headers,
    )
    assert application.status_code == 201
    return application.json()


def test_skill_crud_and_owner_isolation(client):
    owner = register_user(client, "skill-owner")
    other = register_user(client, "skill-other")
    owner_headers = headers(owner)
    other_headers = headers(other)

    created = client.post(
        "/api/skills",
        json={"name": "Python"},
        headers=owner_headers,
    )
    assert created.status_code == 201
    skill_id = created.json()["id"]
    assert "user_id" not in created.json()
    assert client.get("/api/skills", headers=owner_headers).json()[0]["id"] == skill_id
    assert client.get(f"/api/skills/{skill_id}", headers=owner_headers).status_code == 200

    updated = client.put(
        f"/api/skills/{skill_id}",
        json={"name": "Python 3"},
        headers=owner_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Python 3"

    assert client.get(
        f"/api/skills/{skill_id}",
        headers=other_headers,
    ).status_code == 404
    assert client.put(
        f"/api/skills/{skill_id}",
        json={"name": "Changed"},
        headers=other_headers,
    ).status_code == 404
    assert client.delete(
        f"/api/skills/{skill_id}",
        headers=other_headers,
    ).status_code == 404

    assert client.delete(
        f"/api/skills/{skill_id}",
        headers=owner_headers,
    ).status_code == 204


def test_skill_rejects_duplicate_name(client):
    auth = register_user(client, "skill-owner")
    auth_headers = headers(auth)

    assert client.post(
        "/api/skills",
        json={"name": "SQL"},
        headers=auth_headers,
    ).status_code == 201
    duplicate = client.post(
        "/api/skills",
        json={"name": "SQL"},
        headers=auth_headers,
    )

    assert duplicate.status_code == 409


def test_application_skill_association_and_duplicate_rejection(client):
    auth = register_user(client, "skill-owner")
    auth_headers = headers(auth)
    application = create_application(client, auth_headers)
    skill = client.post(
        "/api/skills",
        json={"name": "FastAPI"},
        headers=auth_headers,
    ).json()
    payload = {
        "application_id": application["id"],
        "skill_id": skill["id"],
    }

    created = client.post(
        "/api/application-skills",
        json=payload,
        headers=auth_headers,
    )
    assert created.status_code == 201
    assert created.json() == payload
    assert client.get(
        "/api/application-skills",
        headers=auth_headers,
    ).json() == [payload]

    duplicate = client.post(
        "/api/application-skills",
        json=payload,
        headers=auth_headers,
    )
    assert duplicate.status_code == 409

    deleted = client.delete(
        f"/api/application-skills/{application['id']}/{skill['id']}",
        headers=auth_headers,
    )
    assert deleted.status_code == 204
    assert client.get(
        "/api/application-skills",
        headers=auth_headers,
    ).json() == []


def test_application_skill_rejects_foreign_application_or_skill(client):
    owner = register_user(client, "skill-owner")
    other = register_user(client, "skill-other")
    owner_headers = headers(owner)
    other_headers = headers(other)
    owner_application = create_application(client, owner_headers)
    owner_skill = client.post(
        "/api/skills",
        json={"name": "Owner Skill"},
        headers=owner_headers,
    ).json()
    other_application = create_application(client, other_headers)
    other_skill = client.post(
        "/api/skills",
        json={"name": "Other Skill"},
        headers=other_headers,
    ).json()

    foreign_application = client.post(
        "/api/application-skills",
        json={
            "application_id": other_application["id"],
            "skill_id": owner_skill["id"],
        },
        headers=owner_headers,
    )
    foreign_skill = client.post(
        "/api/application-skills",
        json={
            "application_id": owner_application["id"],
            "skill_id": other_skill["id"],
        },
        headers=owner_headers,
    )
    foreign_delete = client.delete(
        f"/api/application-skills/{other_application['id']}/{owner_skill['id']}",
        headers=owner_headers,
    )

    assert foreign_application.status_code == 404
    assert foreign_skill.status_code == 404
    assert foreign_delete.status_code == 404
