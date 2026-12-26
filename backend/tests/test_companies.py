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
def company_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(company_engine, jwt_secret: str):
    TestSession = sessionmaker(bind=company_engine, expire_on_commit=False)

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


def register_user(client: TestClient, prefix: str) -> dict:
    email = f"{prefix}-{uuid4()}@example.test"
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "minimum8"},
    )
    assert response.status_code == 201
    return response.json()


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def cleanup_company_test_users(client, company_engine):
    yield
    with company_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'company-owner-%'"
                " OR email LIKE 'company-other-%'"
            )
        )


def test_company_crud_requires_authentication(client):
    response = client.get("/api/companies")

    assert response.status_code == 401


def test_company_create_list_get_update_and_delete(client):
    auth = register_user(client, "company-owner")
    headers = auth_headers(auth["access_token"])

    created = client.post(
        "/api/companies",
        json={"name": "Owned Company", "website": "https://example.test"},
        headers=headers,
    )
    assert created.status_code == 201
    company = created.json()
    company_id = company["id"]
    assert company["name"] == "Owned Company"
    assert "user_id" not in company

    listed = client.get("/api/companies", headers=headers)
    assert listed.status_code == 200
    assert company_id in [item["id"] for item in listed.json()]

    detail = client.get(f"/api/companies/{company_id}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["website"] == "https://example.test"

    updated = client.put(
        f"/api/companies/{company_id}",
        json={"name": "Updated Company", "website": None},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated Company"

    deleted = client.delete(
        f"/api/companies/{company_id}",
        headers=headers,
    )
    assert deleted.status_code == 204
    assert client.get(
        f"/api/companies/{company_id}",
        headers=headers,
    ).status_code == 404


def test_company_create_rejects_duplicate_owned_name(client):
    auth = register_user(client, "company-owner")
    headers = auth_headers(auth["access_token"])

    first = client.post(
        "/api/companies",
        json={"name": "Duplicate Company"},
        headers=headers,
    )
    duplicate = client.post(
        "/api/companies",
        json={"name": "Duplicate Company"},
        headers=headers,
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409


def test_company_create_rejects_empty_name(client):
    auth = register_user(client, "company-owner")

    response = client.post(
        "/api/companies",
        json={"name": ""},
        headers=auth_headers(auth["access_token"]),
    )

    assert response.status_code == 422


def test_company_update_rejects_null_name(client):
    auth = register_user(client, "company-owner")
    headers = auth_headers(auth["access_token"])
    created = client.post(
        "/api/companies",
        json={"name": "Non-null name"},
        headers=headers,
    )

    response = client.put(
        f"/api/companies/{created.json()['id']}",
        json={"name": None},
        headers=headers,
    )

    assert response.status_code == 422


def test_company_delete_conflicts_when_applications_reference_it(client):
    auth = register_user(client, "company-owner")
    headers = auth_headers(auth["access_token"])
    company = client.post(
        "/api/companies",
        json={"name": "Referenced Company"},
        headers=headers,
    )
    assert company.status_code == 201
    application = client.post(
        "/api/applications",
        json={
            "company_id": company.json()["id"],
            "job_title": "Linked Application",
        },
        headers=headers,
    )
    assert application.status_code == 201

    response = client.delete(
        f"/api/companies/{company.json()['id']}",
        headers=headers,
    )

    assert response.status_code == 409
    assert client.get(
        f"/api/companies/{company.json()['id']}",
        headers=headers,
    ).status_code == 200
    assert client.get(
        f"/api/applications/{application.json()['id']}",
        headers=headers,
    ).status_code == 200


def test_company_isolation_returns_404_for_other_owner(client):
    owner = register_user(client, "company-owner")
    other = register_user(client, "company-other")
    owner_headers = auth_headers(owner["access_token"])
    other_headers = auth_headers(other["access_token"])

    created = client.post(
        "/api/companies",
        json={"name": "Private Company"},
        headers=owner_headers,
    )
    company_id = created.json()["id"]

    assert client.get(
        f"/api/companies/{company_id}",
        headers=other_headers,
    ).status_code == 404
    assert client.put(
        f"/api/companies/{company_id}",
        json={"name": "Stolen Company"},
        headers=other_headers,
    ).status_code == 404
    assert client.delete(
        f"/api/companies/{company_id}",
        headers=other_headers,
    ).status_code == 404
    assert client.get(
        "/api/companies",
        headers=other_headers,
    ).json() == []
