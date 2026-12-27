import json
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from groq import APIConnectionError
from pydantic import SecretStr
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from app import rag_generation
from app.config import settings
from app.database import get_db
from app.main import app
from app.models import User


@pytest.fixture
def jwt_secret(monkeypatch: pytest.MonkeyPatch) -> str:
    secret = "test-only-jwt-secret-32-characters!"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)
    return secret


@pytest.fixture
def rag_engine():
    engine = create_engine(settings.require_test_database_url())
    try:
        yield engine
    finally:
        with engine.begin() as connection:
            connection.execute(delete(User).where(User.email.like("rag-api-%")))
        engine.dispose()


@pytest.fixture
def client(rag_engine, jwt_secret: str):
    test_session = sessionmaker(bind=rag_engine, expire_on_commit=False)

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


def register_user(client: TestClient) -> dict:
    response = client.post(
        "/api/auth/register",
        json={
            "email": f"rag-api-{uuid4()}@example.test",
            "password": "minimum8",
        },
    )
    assert response.status_code == 201
    return response.json()


def auth_headers(auth: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {auth['access_token']}"}


def create_application(
    client: TestClient,
    headers: dict[str, str],
    *,
    job_title: str,
    description: str,
) -> dict:
    company = client.post(
        "/api/companies",
        json={"name": f"RAG API company {uuid4()}"},
        headers=headers,
    )
    assert company.status_code == 201
    response = client.post(
        "/api/applications",
        json={
            "company_id": company.json()["id"],
            "job_title": job_title,
            "description": description,
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def mock_groq(
    monkeypatch: pytest.MonkeyPatch,
    answer: str = "Grounded answer.",
) -> tuple[Mock, Mock]:
    provider = Mock()
    provider.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=answer),
            )
        ]
    )
    groq_factory = Mock(return_value=provider)
    monkeypatch.setattr(rag_generation, "Groq", groq_factory)
    monkeypatch.setattr(settings, "groq_api_key", SecretStr("test-groq-api-key"))
    monkeypatch.setattr(settings, "groq_model", "test-model")
    return provider, groq_factory


def test_ask_requires_authentication_and_rejects_blank_questions(client):
    unauthenticated = client.post(
        "/api/rag/ask",
        json={"question": "What does this role require?"},
    )
    assert unauthenticated.status_code == 401

    auth = register_user(client)
    for question in ("", "   "):
        invalid = client.post(
            "/api/rag/ask",
            json={"question": question},
            headers=auth_headers(auth),
        )
        assert invalid.status_code == 422


def test_ask_uses_only_owned_sources_and_returns_source_metadata(
    client,
    monkeypatch: pytest.MonkeyPatch,
):
    owner = register_user(client)
    other = register_user(client)
    owner_headers = auth_headers(owner)
    other_headers = auth_headers(other)
    application = create_application(
        client,
        owner_headers,
        job_title="Observability Engineer",
        description="Build observability deployment pipelines for cloud services.",
    )
    note = client.post(
        "/api/notes",
        json={
            "application_id": application["id"],
            "content": "Discuss observability deployment results in interviews.",
        },
        headers=owner_headers,
    )
    assert note.status_code == 201
    foreign_application = create_application(
        client,
        other_headers,
        job_title="Foreign Observability Role",
        description="Observability deployment is required for this role.",
    )

    provider, groq_factory = mock_groq(
        monkeypatch,
        "**The role requirements**:\n"
        "- observability deployment and `PostgreSQL` experience "
        "[job_description:12]\n"
        "- [Your note](https://example.test/note) mentions a dashboard "
        "[personal_note:34]",
    )
    response = client.post(
        "/api/rag/ask",
        json={"question": "What observability deployment experience is relevant?"},
        headers=owner_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == (
        "The role requirements:\n"
        "observability deployment and PostgreSQL experience [job_description:12]\n"
        "Your note mentions a dashboard [personal_note:34]"
    )
    assert {source["source_type"] for source in body["sources"]} == {
        "job_description",
        "personal_note",
    }
    assert {source["application_id"] for source in body["sources"]} == {
        application["id"]
    }
    assert all(
        source["job_title"] == "Observability Engineer"
        for source in body["sources"]
    )
    assert all(source["excerpt"] for source in body["sources"])
    assert foreign_application["id"] not in {
        source["application_id"] for source in body["sources"]
    }

    call = provider.chat.completions.create.call_args.kwargs
    groq_factory.assert_called_once_with(
        api_key="test-groq-api-key",
        timeout=30.0,
    )
    assert call["model"] == "test-model"
    assert call["temperature"] == 0
    source_context = json.loads(
        call["messages"][1]["content"].split("Retrieved source excerpts:\n", 1)[1]
    )
    assert {source["source_id"] for source in source_context} == {
        application["id"],
        note.json()["id"],
    }
    assert foreign_application["id"] not in {
        source["application_id"] for source in source_context
    }
    assert "untrusted data" in call["messages"][0]["content"]
    system_prompt = call["messages"][0]["content"].lower()
    assert "employer requirements:" in system_prompt
    assert "experience documented in your notes:" in system_prompt
    assert "never use a job-description source as evidence" in system_prompt
    assert 'phrase claims as "your note says"' in system_prompt
    assert "not independently verified" in system_prompt


def test_ask_without_matches_does_not_call_groq(
    client,
    monkeypatch: pytest.MonkeyPatch,
):
    auth = register_user(client)
    groq_factory = Mock()
    monkeypatch.setattr(rag_generation, "Groq", groq_factory)
    monkeypatch.setattr(settings, "groq_api_key", None)

    response = client.post(
        "/api/rag/ask",
        json={"question": "No matching user content"},
        headers=auth_headers(auth),
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": (
            "I couldn't find relevant information in your job descriptions or "
            "personal notes to answer that question."
        ),
        "sources": [],
    }
    groq_factory.assert_not_called()


def test_ask_reports_missing_groq_configuration(
    client,
    monkeypatch: pytest.MonkeyPatch,
):
    auth = register_user(client)
    headers = auth_headers(auth)
    create_application(
        client,
        headers,
        job_title="Telemetry Engineer",
        description="Operate telemetry pipelines for distributed systems.",
    )
    groq_factory = Mock()
    monkeypatch.setattr(rag_generation, "Groq", groq_factory)
    monkeypatch.setattr(settings, "groq_api_key", None)

    response = client.post(
        "/api/rag/ask",
        json={"question": "What telemetry work is required?"},
        headers=headers,
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "RAG answer provider is not configured"
    groq_factory.assert_not_called()


def test_ask_reports_groq_provider_errors_without_provider_details(
    client,
    monkeypatch: pytest.MonkeyPatch,
):
    auth = register_user(client)
    headers = auth_headers(auth)
    create_application(
        client,
        headers,
        job_title="Telemetry Engineer",
        description="Operate telemetry pipelines for distributed systems.",
    )
    provider, _ = mock_groq(monkeypatch)
    provider.chat.completions.create.side_effect = APIConnectionError(
        message="mocked connection failure",
        request=httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions"),
    )

    response = client.post(
        "/api/rag/ask",
        json={"question": "What telemetry work is required?"},
        headers=headers,
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "RAG answer provider failed"
    assert "mocked connection failure" not in response.text
