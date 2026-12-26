from uuid import uuid4

import pytest
from sqlalchemy import create_engine, insert, inspect, select, text
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.models import (
    Application,
    ApplicationSkill,
    ApplicationStatus,
    Company,
    Skill,
    User,
)


@pytest.fixture(scope="module")
def migrated_test_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            database_name = connection.scalar(text("SELECT current_database()"))
            assert database_name == "careerpilot_test"
        yield engine
    finally:
        engine.dispose()


def test_migrations_created_required_schema_and_status_data(migrated_test_engine):
    inspector = inspect(migrated_test_engine)
    expected_tables = {
        "users",
        "companies",
        "applications",
        "application_statuses",
        "interviews",
        "deadlines",
        "skills",
        "application_skills",
        "personal_notes",
        "alembic_version",
    }

    assert expected_tables <= set(inspector.get_table_names())
    assert "upcoming_interview_reminders" in inspector.get_view_names()

    with migrated_test_engine.connect() as connection:
        statuses = connection.execute(
            select(ApplicationStatus.code, ApplicationStatus.label)
        ).all()
        assert dict(statuses) == {
            "saved": "Saved",
            "applied": "Applied",
            "interviewing": "Interviewing",
            "offer_received": "Offer Received",
            "rejected": "Rejected",
            "withdrawn": "Withdrawn",
        }


def test_database_default_persists_saved_status(migrated_test_engine):
    with migrated_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            user_id = connection.scalar(
                insert(User)
                .values(email=f"schema-{uuid4()}@example.test")
                .returning(User.id)
            )
            company_id = connection.scalar(
                insert(Company)
                .values(user_id=user_id, name=f"Company {uuid4()}")
                .returning(Company.id)
            )
            application = connection.execute(
                insert(Application)
                .values(
                    user_id=user_id,
                    company_id=company_id,
                    job_title="Schema validation",
                )
                .returning(Application.id, Application.status_code)
            ).one()

            assert application.status_code == "saved"
        finally:
            transaction.rollback()


def test_database_rejects_cross_user_company_reference(migrated_test_engine):
    with migrated_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            first_user_id = connection.scalar(
                insert(User)
                .values(email=f"owner-{uuid4()}@example.test")
                .returning(User.id)
            )
            second_user_id = connection.scalar(
                insert(User)
                .values(email=f"other-{uuid4()}@example.test")
                .returning(User.id)
            )
            company_id = connection.scalar(
                insert(Company)
                .values(user_id=first_user_id, name=f"Company {uuid4()}")
                .returning(Company.id)
            )

            with pytest.raises(IntegrityError):
                with connection.begin_nested():
                    connection.execute(
                        insert(Application).values(
                            user_id=second_user_id,
                            company_id=company_id,
                            job_title="Invalid cross-user reference",
                        )
                    )
        finally:
            transaction.rollback()


def test_database_rejects_cross_user_skill_association(migrated_test_engine):
    with migrated_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            first_user_id = connection.scalar(
                insert(User)
                .values(email=f"owner-{uuid4()}@example.test")
                .returning(User.id)
            )
            second_user_id = connection.scalar(
                insert(User)
                .values(email=f"other-{uuid4()}@example.test")
                .returning(User.id)
            )
            first_company_id = connection.scalar(
                insert(Company)
                .values(user_id=first_user_id, name=f"Company {uuid4()}")
                .returning(Company.id)
            )
            second_company_id = connection.scalar(
                insert(Company)
                .values(user_id=second_user_id, name=f"Company {uuid4()}")
                .returning(Company.id)
            )
            first_application_id = connection.scalar(
                insert(Application)
                .values(
                    user_id=first_user_id,
                    company_id=first_company_id,
                    job_title="Owner application",
                )
                .returning(Application.id)
            )
            second_application_id = connection.scalar(
                insert(Application)
                .values(
                    user_id=second_user_id,
                    company_id=second_company_id,
                    job_title="Other application",
                )
                .returning(Application.id)
            )
            skill_id = connection.scalar(
                insert(Skill)
                .values(user_id=first_user_id, name=f"Skill {uuid4()}")
                .returning(Skill.id)
            )

            with pytest.raises(IntegrityError):
                with connection.begin_nested():
                    connection.execute(
                        insert(ApplicationSkill).values(
                            user_id=second_user_id,
                            application_id=second_application_id,
                            skill_id=skill_id,
                        )
                    )
        finally:
            transaction.rollback()
