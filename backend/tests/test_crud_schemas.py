from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, insert, select, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.crud import get_owned_or_404
from app.models import Company, User
from app.schemas import (
    ApplicationCreate,
    ApplicationStatusResponse,
    ApplicationUpdate,
    CompanyCreate,
    CompanyUpdate,
    DeadlineCreate,
    InterviewCreate,
    PersonalNoteCreate,
    SkillCreate,
)


@pytest.fixture
def crud_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


def test_application_create_defaults_saved_status_and_accepts_owned_company():
    payload = ApplicationCreate(company_id=12, job_title="Backend Engineer")

    assert payload.status_code == "saved"
    assert payload.company_id == 12


def test_crud_schemas_reject_malformed_and_short_values():
    with pytest.raises(ValueError):
        CompanyCreate(name="")

    with pytest.raises(ValueError):
        SkillCreate(name="")

    with pytest.raises(ValueError):
        ApplicationUpdate(status_code="unknown")


def test_application_status_schema_exposes_only_lookup_fields():
    status = ApplicationStatusResponse(
        code="saved",
        label="Saved",
        display_order=1,
    )

    assert status.model_dump() == {
        "code": "saved",
        "label": "Saved",
        "display_order": 1,
    }


def test_shared_request_schemas_accept_existing_resource_fields():
    assert InterviewCreate(
        application_id=1,
        scheduled_at="2030-01-15T15:00:00+00:00",
    ).status == "scheduled"
    assert DeadlineCreate(
        application_id=1,
        title="Submit application",
        due_at="2030-01-10T17:00:00+00:00",
    ).title == "Submit application"
    assert PersonalNoteCreate(
        application_id=1,
        content="Preparation notes",
    ).content == "Preparation notes"


def test_get_owned_or_404_returns_owned_record_and_rejects_other_owner(crud_engine):
    Session = sessionmaker(bind=crud_engine, expire_on_commit=False)

    with Session.begin() as session:
        owner_id = session.scalar(
            insert(User)
            .values(email=f"crud-owner-{uuid4()}@example.test")
            .returning(User.id)
        )
        other_id = session.scalar(
            insert(User)
            .values(email=f"crud-other-{uuid4()}@example.test")
            .returning(User.id)
        )
        company_id = session.scalar(
            insert(Company)
            .values(user_id=owner_id, name=f"CRUD Company {uuid4()}")
            .returning(Company.id)
        )

    with Session() as session:
        owned = get_owned_or_404(session, Company, company_id, owner_id)
        assert owned.id == company_id

        with pytest.raises(HTTPException) as error:
            get_owned_or_404(session, Company, company_id, other_id)
        assert error.value.status_code == 404
        assert error.value.detail == "Resource not found"

    with crud_engine.begin() as connection:
        connection.execute(text("DELETE FROM users WHERE id = :owner_id"), {"owner_id": owner_id})
        connection.execute(text("DELETE FROM users WHERE id = :other_id"), {"other_id": other_id})
