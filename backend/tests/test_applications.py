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
def application_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(application_engine, jwt_secret: str):
    test_session = sessionmaker(bind=application_engine, expire_on_commit=False)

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
    with application_engine.begin() as connection:
        connection.execute(
            text(
                "DELETE FROM users WHERE email LIKE 'application-owner-%'"
                " OR email LIKE 'application-other-%'"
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


def create_company(client: TestClient, headers: dict, name: str) -> dict:
    response = client.post(
        "/api/companies",
        json={"name": name},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def create_application(
    client: TestClient,
    headers: dict,
    company_id: int,
    title: str,
    status_code: str | None = None,
) -> dict:
    payload = {"company_id": company_id, "job_title": title}
    if status_code is not None:
        payload["status_code"] = status_code
    response = client.post(
        "/api/applications",
        json=payload,
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def test_application_crud_preserves_saved_default(client):
    auth = register_user(client, "application-owner")
    headers = auth_headers(auth)
    company = create_company(client, headers, f"Company {uuid4()}")

    created = create_application(client, headers, company["id"], "Backend Engineer")
    application_id = created["id"]
    assert created["status_code"] == "saved"
    assert "user_id" not in created

    listed = client.get("/api/applications", headers=headers)
    assert listed.status_code == 200
    assert application_id in [item["id"] for item in listed.json()]

    detail = client.get(f"/api/applications/{application_id}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["job_title"] == "Backend Engineer"

    updated = client.put(
        f"/api/applications/{application_id}",
        json={"job_title": "Senior Backend Engineer", "status_code": "applied"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["job_title"] == "Senior Backend Engineer"
    assert updated.json()["status_code"] == "applied"

    deleted = client.delete(
        f"/api/applications/{application_id}",
        headers=headers,
    )
    assert deleted.status_code == 204
    assert client.get(
        f"/api/applications/{application_id}",
        headers=headers,
    ).status_code == 404


def test_application_filters_by_owned_company_and_status(client):
    auth = register_user(client, "application-owner")
    headers = auth_headers(auth)
    company_one = create_company(client, headers, f"Filter One {uuid4()}")
    company_two = create_company(client, headers, f"Filter Two {uuid4()}")
    applied = create_application(
        client, headers, company_one["id"], "Applied Role", "applied"
    )
    create_application(client, headers, company_one["id"], "Saved Role")
    create_application(client, headers, company_two["id"], "Other Company Role")

    by_company = client.get(
        "/api/applications",
        params={"company_id": company_one["id"]},
        headers=headers,
    )
    by_status = client.get(
        "/api/applications",
        params={"status_code": "applied"},
        headers=headers,
    )
    by_both = client.get(
        "/api/applications",
        params={"company_id": company_one["id"], "status_code": "applied"},
        headers=headers,
    )

    assert len(by_company.json()) == 2
    assert [item["id"] for item in by_status.json()] == [applied["id"]]
    assert [item["id"] for item in by_both.json()] == [applied["id"]]


def test_application_rejects_foreign_company_on_create_or_update(client):
    owner = register_user(client, "application-owner")
    other = register_user(client, "application-other")
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    owner_company = create_company(client, owner_headers, f"Owner Co {uuid4()}")
    other_company = create_company(client, other_headers, f"Other Co {uuid4()}")
    application = create_application(
        client, owner_headers, owner_company["id"], "Owned Role"
    )

    create_foreign = client.post(
        "/api/applications",
        json={"company_id": other_company["id"], "job_title": "Invalid Role"},
        headers=owner_headers,
    )
    update_foreign = client.put(
        f"/api/applications/{application['id']}",
        json={"company_id": other_company["id"]},
        headers=owner_headers,
    )

    assert create_foreign.status_code == 404
    assert update_foreign.status_code == 404


def test_application_access_is_isolated_between_users(client):
    owner = register_user(client, "application-owner")
    other = register_user(client, "application-other")
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    company = create_company(client, owner_headers, f"Private Co {uuid4()}")
    application = create_application(
        client, owner_headers, company["id"], "Private Role"
    )
    application_id = application["id"]

    assert client.get(
        f"/api/applications/{application_id}",
        headers=other_headers,
    ).status_code == 404
    assert client.put(
        f"/api/applications/{application_id}",
        json={"job_title": "Changed"},
        headers=other_headers,
    ).status_code == 404
    assert client.delete(
        f"/api/applications/{application_id}",
        headers=other_headers,
    ).status_code == 404
    assert client.get(
        "/api/applications",
        headers=other_headers,
    ).json() == []


def test_application_rejects_invalid_status(client):
    auth = register_user(client, "application-owner")
    headers = auth_headers(auth)
    company = create_company(client, headers, f"Status Co {uuid4()}")

    response = client.post(
        "/api/applications",
        json={
            "company_id": company["id"],
            "job_title": "Invalid Status",
            "status_code": "unknown",
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_application_filter_rejects_invalid_status(client):
    auth = register_user(client, "application-owner")

    response = client.get(
        "/api/applications",
        params={"status_code": "unknown"},
        headers=auth_headers(auth),
    )

    assert response.status_code == 422
