from datetime import date, datetime, timezone

from sqlalchemy import insert, select, text
from sqlalchemy.engine import Connection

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


USERS = (
    "seed-alex@example.test",
    "seed-jordan@example.test",
)


def _get_or_create_user(connection: Connection, email: str) -> int:
    user_id = connection.scalar(select(User.id).where(User.email == email))
    if user_id is not None:
        return user_id
    return connection.scalar(
        insert(User).values(email=email).returning(User.id)
    )


def _get_or_create_company(
    connection: Connection,
    user_id: int,
    name: str,
) -> int:
    company_id = connection.scalar(
        select(Company.id).where(
            Company.user_id == user_id,
            Company.name == name,
        )
    )
    if company_id is not None:
        return company_id
    return connection.scalar(
        insert(Company)
        .values(user_id=user_id, name=name, website="https://example.test")
        .returning(Company.id)
    )


def _get_or_create_application(
    connection: Connection,
    user_id: int,
    company_id: int,
    job_title: str,
    status_code: str,
) -> int:
    application_id = connection.scalar(
        select(Application.id).where(
            Application.user_id == user_id,
            Application.company_id == company_id,
            Application.job_title == job_title,
        )
    )
    if application_id is not None:
        return application_id
    return connection.scalar(
        insert(Application)
        .values(
            user_id=user_id,
            company_id=company_id,
            status_code=status_code,
            job_title=job_title,
            job_url="https://example.test/jobs",
            description="Synthetic development seed record.",
            applied_at=date(2026, 12, 1),
        )
        .returning(Application.id)
    )


def seed_database(connection: Connection) -> None:
    database_name = connection.scalar(text("SELECT current_database()"))
    if database_name not in {"careerpilot", "careerpilot_test"}:
        raise RuntimeError(
            "Development seed data requires careerpilot or careerpilot_test"
        )

    expected_statuses = connection.execute(
        select(ApplicationStatus.code)
    ).scalars()
    assert set(expected_statuses) >= {
        "saved",
        "applied",
        "interviewing",
        "offer_received",
        "rejected",
        "withdrawn",
    }

    alex_id = _get_or_create_user(connection, USERS[0])
    jordan_id = _get_or_create_user(connection, USERS[1])

    alex_company_id = _get_or_create_company(
        connection, alex_id, "Synthetic Atlas Labs"
    )
    jordan_company_id = _get_or_create_company(
        connection, jordan_id, "Synthetic Beacon Studio"
    )

    alex_application_id = _get_or_create_application(
        connection,
        alex_id,
        alex_company_id,
        "Junior Software Engineer",
        "interviewing",
    )
    jordan_application_id = _get_or_create_application(
        connection,
        jordan_id,
        jordan_company_id,
        "Graduate Data Analyst",
        "applied",
    )

    alex_skill_id = connection.scalar(
        select(Skill.id).where(
            Skill.user_id == alex_id,
            Skill.name == "Python",
        )
    )
    if alex_skill_id is None:
        alex_skill_id = connection.scalar(
            insert(Skill)
            .values(user_id=alex_id, name="Python")
            .returning(Skill.id)
        )

    jordan_skill_id = connection.scalar(
        select(Skill.id).where(
            Skill.user_id == jordan_id,
            Skill.name == "SQL",
        )
    )
    if jordan_skill_id is None:
        jordan_skill_id = connection.scalar(
            insert(Skill)
            .values(user_id=jordan_id, name="SQL")
            .returning(Skill.id)
        )

    association_exists = connection.scalar(
        select(ApplicationSkill.user_id).where(
            ApplicationSkill.user_id == alex_id,
            ApplicationSkill.application_id == alex_application_id,
            ApplicationSkill.skill_id == alex_skill_id,
        )
    )
    if association_exists is None:
        connection.execute(
            insert(ApplicationSkill).values(
                user_id=alex_id,
                application_id=alex_application_id,
                skill_id=alex_skill_id,
            )
        )

    interview_exists = connection.scalar(
        select(Interview.id).where(
            Interview.user_id == alex_id,
            Interview.application_id == alex_application_id,
            Interview.scheduled_at
            == datetime(2030, 1, 15, 15, 0, tzinfo=timezone.utc),
        )
    )
    if interview_exists is None:
        connection.execute(
            insert(Interview).values(
                user_id=alex_id,
                application_id=alex_application_id,
                scheduled_at=datetime(2030, 1, 15, 15, 0, tzinfo=timezone.utc),
                status="scheduled",
                interview_type="Technical",
                location="Synthetic office",
                meeting_url="https://example.test/meeting",
            )
        )

    deadline_exists = connection.scalar(
        select(Deadline.id).where(
            Deadline.user_id == jordan_id,
            Deadline.application_id == jordan_application_id,
            Deadline.title == "Submit application",
        )
    )
    if deadline_exists is None:
        connection.execute(
            insert(Deadline).values(
                user_id=jordan_id,
                application_id=jordan_application_id,
                title="Submit application",
                due_at=datetime(2030, 1, 10, 17, 0, tzinfo=timezone.utc),
                description="Synthetic seed deadline.",
            )
        )

    note_exists = connection.scalar(
        select(PersonalNote.id).where(
            PersonalNote.user_id == alex_id,
            PersonalNote.application_id == alex_application_id,
            PersonalNote.content == "Prepare synthetic interview examples.",
        )
    )
    if note_exists is None:
        connection.execute(
            insert(PersonalNote).values(
                user_id=alex_id,
                application_id=alex_application_id,
                content="Prepare synthetic interview examples.",
            )
        )
