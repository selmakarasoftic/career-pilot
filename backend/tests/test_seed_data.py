import pytest
from unittest.mock import Mock
from sqlalchemy import create_engine, func, select, text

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
from app.seed_data import seed_database


@pytest.fixture(scope="module")
def seed_engine():
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            assert (
                connection.scalar(text("SELECT current_database()"))
                == "careerpilot_test"
            )
        yield engine
    finally:
        engine.dispose()


def test_seed_data_is_repeatable_and_preserves_statuses(seed_engine):
    with seed_engine.begin() as connection:
        transaction = connection.begin_nested()
        try:
            seed_database(connection)
            seed_database(connection)

            status_count = connection.scalar(
                select(func.count()).select_from(ApplicationStatus)
            )
            assert status_count == 6

            user_count = connection.scalar(
                select(func.count()).select_from(User).where(
                    User.email.like("seed-%@example.test")
                )
            )
            company_count = connection.scalar(
                select(func.count()).select_from(Company).where(
                    Company.name.like("Synthetic %")
                )
            )
            application_count = connection.scalar(
                select(func.count()).select_from(Application).where(
                    Application.job_title.in_((
                        "Junior Software Engineer",
                        "Graduate Data Analyst",
                    ))
                )
            )
            interview_count = connection.scalar(
                select(func.count()).select_from(Interview).where(
                    Interview.interview_type == "Technical"
                )
            )
            deadline_count = connection.scalar(
                select(func.count()).select_from(Deadline).where(
                    Deadline.title == "Submit application"
                )
            )
            skill_count = connection.scalar(
                select(func.count()).select_from(Skill).where(
                    Skill.name.in_(("Python", "SQL"))
                )
            )
            association_count = connection.scalar(
                select(func.count()).select_from(ApplicationSkill)
            )
            note_count = connection.scalar(
                select(func.count()).select_from(PersonalNote).where(
                    PersonalNote.content
                    == "Prepare synthetic interview examples."
                )
            )

            assert user_count == 2
            assert company_count == 2
            assert application_count == 2
            assert interview_count == 1
            assert deadline_count == 1
            assert skill_count >= 2
            assert association_count >= 1
            assert note_count == 1
        finally:
            transaction.rollback()


@pytest.mark.parametrize("database_name", ["unrelated"])
def test_seed_database_rejects_unknown_database_name(database_name):
    connection = Mock()
    connection.scalar.return_value = database_name

    with pytest.raises(
        RuntimeError,
        match="requires careerpilot or careerpilot_test",
    ):
        seed_database(connection)
