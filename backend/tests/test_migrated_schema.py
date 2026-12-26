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
    Deadline,
    Interview,
    PersonalNote,
    Skill,
    User,
)
from app.security import hash_password, verify_password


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


def test_users_password_hash_column_exists(migrated_test_engine):
    inspector = inspect(migrated_test_engine)
    user_columns = {column["name"] for column in inspector.get_columns("users")}

    assert "password_hash" in user_columns


def test_password_hash_persists_as_hash_without_plaintext(migrated_test_engine):
    plaintext_password = "minimum8"

    with migrated_test_engine.begin() as connection:
        user_id = connection.scalar(
            insert(User)
            .values(
                email=f"auth-{uuid4()}@example.test",
                password_hash=hash_password(plaintext_password),
            )
            .returning(User.id)
        )

    with migrated_test_engine.connect() as connection:
        persisted_hash = connection.scalar(
            select(User.password_hash).where(User.id == user_id)
        )

    assert persisted_hash != plaintext_password
    assert verify_password(plaintext_password, persisted_hash)

    with migrated_test_engine.begin() as cleanup:
        cleanup.execute(
            text("DELETE FROM users WHERE id = :user_id"),
            {"user_id": user_id},
        )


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


def test_database_persists_all_entities_and_relationships(migrated_test_engine):
    with migrated_test_engine.begin() as connection:
        user_id = connection.scalar(
            insert(User)
            .values(email=f"persistence-{uuid4()}@example.test")
            .returning(User.id)
        )
        company_id = connection.scalar(
            insert(Company)
            .values(user_id=user_id, name=f"Persistent Co {uuid4()}")
            .returning(Company.id)
        )
        application_id = connection.scalar(
            insert(Application)
            .values(
                user_id=user_id,
                company_id=company_id,
                job_title="Persistent application",
            )
            .returning(Application.id)
        )
        interview_id = connection.scalar(
            insert(Interview)
            .values(
                user_id=user_id,
                application_id=application_id,
                scheduled_at="2030-01-15T15:00:00+00:00",
            )
            .returning(Interview.id)
        )
        deadline_id = connection.scalar(
            insert(Deadline)
            .values(
                user_id=user_id,
                application_id=application_id,
                title="Persistent deadline",
                due_at="2030-01-10T17:00:00+00:00",
            )
            .returning(Deadline.id)
        )
        skill_id = connection.scalar(
            insert(Skill)
            .values(user_id=user_id, name=f"Skill {uuid4()}")
            .returning(Skill.id)
        )
        connection.execute(
            insert(ApplicationSkill).values(
                user_id=user_id,
                application_id=application_id,
                skill_id=skill_id,
            )
        )
        note_id = connection.scalar(
            insert(PersonalNote)
            .values(
                user_id=user_id,
                application_id=application_id,
                content="Persistent synthetic note.",
            )
            .returning(PersonalNote.id)
        )

    with migrated_test_engine.connect() as reloaded:
        assert reloaded.scalar(
            select(User.id).where(User.id == user_id)
        ) == user_id
        assert reloaded.scalar(
            select(Company.id).where(Company.id == company_id)
        ) == company_id
        assert reloaded.scalar(
            select(Application.id).where(Application.id == application_id)
        ) == application_id
        assert reloaded.scalar(
            select(Interview.id).where(Interview.id == interview_id)
        ) == interview_id
        assert reloaded.scalar(
            select(Deadline.id).where(Deadline.id == deadline_id)
        ) == deadline_id
        assert reloaded.scalar(
            select(Skill.id).where(Skill.id == skill_id)
        ) == skill_id
        assert reloaded.scalar(
            select(ApplicationSkill.user_id).where(
                ApplicationSkill.application_id == application_id,
                ApplicationSkill.skill_id == skill_id,
            )
        ) == user_id
        assert reloaded.scalar(
            select(PersonalNote.id).where(PersonalNote.id == note_id)
        ) == note_id

    with migrated_test_engine.begin() as cleanup:
        cleanup.execute(text("DELETE FROM users WHERE id = :user_id"), {"user_id": user_id})
