from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, insert, text
from sqlalchemy.exc import DBAPIError

from app.config import settings
from app.models import Application, Company, Interview, User
from app.n8n_reminder_access import (
    REMINDER_ROLE,
    provision_reminder_role,
)


@pytest.fixture(scope="module")
def reminder_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT current_database()")) == "careerpilot_test"
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(scope="module")
def reminder_role(reminder_engine):
    with reminder_engine.begin() as connection:
        provision_reminder_role(connection, "test-only-placeholder")

    yield REMINDER_ROLE

    with reminder_engine.begin() as connection:
        connection.exec_driver_sql(
            f'DROP OWNED BY "{REMINDER_ROLE}"'
        )
        connection.exec_driver_sql(
            f'DROP ROLE IF EXISTS "{REMINDER_ROLE}"'
        )


def test_reminder_role_permissions(reminder_engine, reminder_role):
    with reminder_engine.begin() as connection:
        transaction = connection.begin_nested()
        try:
            connection.exec_driver_sql(f'SET LOCAL ROLE "{reminder_role}"')
            connection.execute(
                text("SELECT * FROM upcoming_interview_reminders LIMIT 0")
            )

            with pytest.raises(DBAPIError):
                connection.execute(text("SELECT * FROM users"))

            with pytest.raises(DBAPIError):
                connection.execute(
                    text(
                        "INSERT INTO users (email) "
                        "VALUES ('unauthorized@example.test')"
                    )
                )

            with pytest.raises(DBAPIError):
                connection.execute(text("UPDATE users SET email = email"))

            with pytest.raises(DBAPIError):
                connection.execute(text("DELETE FROM users"))

            with pytest.raises(DBAPIError):
                connection.execute(
                    text("CREATE TABLE public.unauthorized_role_change (id integer)")
                )

            with pytest.raises(DBAPIError):
                connection.execute(text("CREATE ROLE unauthorized_role"))
        finally:
            transaction.rollback()


def test_reminder_view_filters_and_scope(reminder_engine, reminder_role):
    with reminder_engine.begin() as connection:
        transaction = connection.begin_nested()
        try:
            user_id = connection.scalar(
                insert(User)
                .values(email=f"reminder-{uuid4()}@example.test")
                .returning(User.id)
            )
            company_id = connection.scalar(
                insert(Company)
                .values(user_id=user_id, name=f"Reminder Co {uuid4()}")
                .returning(Company.id)
            )
            application_id = connection.scalar(
                insert(Application)
                .values(
                    user_id=user_id,
                    company_id=company_id,
                    job_title="Reminder Application",
                )
                .returning(Application.id)
            )
            future_id = connection.scalar(
                insert(Interview)
                .values(
                    user_id=user_id,
                    application_id=application_id,
                    scheduled_at=datetime.now(timezone.utc) + timedelta(days=1),
                    status="scheduled",
                    meeting_url="https://example.test/meeting",
                )
                .returning(Interview.id)
            )
            connection.execute(
                insert(Interview).values(
                    user_id=user_id,
                    application_id=application_id,
                    scheduled_at=datetime.now(timezone.utc) - timedelta(days=1),
                    status="scheduled",
                )
            )
            connection.execute(
                insert(Interview).values(
                    user_id=user_id,
                    application_id=application_id,
                    scheduled_at=datetime.now(timezone.utc) + timedelta(days=2),
                    status="completed",
                )
            )

            connection.exec_driver_sql(f'SET LOCAL ROLE "{reminder_role}"')
            rows = connection.execute(
                text(
                    "SELECT interview_id, recipient_email, job_title, "
                    "company_name, meeting_url "
                    "FROM upcoming_interview_reminders"
                )
            ).all()

            matching = [row for row in rows if row.interview_id == future_id]
            assert len(matching) == 1
            assert matching[0].recipient_email.endswith("@example.test")
            assert matching[0].job_title == "Reminder Application"
            assert matching[0].company_name.startswith("Reminder Co ")
            assert matching[0].meeting_url == "https://example.test/meeting"
        finally:
            transaction.rollback()
