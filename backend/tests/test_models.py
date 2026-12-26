from sqlalchemy import ForeignKeyConstraint
from sqlalchemy.orm import configure_mappers

from app.models import Application, ApplicationSkill, Base, User


def test_model_metadata_contains_required_tables() -> None:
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
    }

    assert expected_tables <= set(Base.metadata.tables)


def test_models_configure_without_creating_database_tables() -> None:
    configure_mappers()

    assert Base.metadata.sorted_tables


def test_applications_enforce_company_ownership_and_saved_default() -> None:
    application_table = Application.__table__
    company_ownership = next(
        constraint
        for constraint in application_table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
        and constraint.name == "fk_applications_user_company"
    )

    assert [column.name for column in company_ownership.columns] == [
        "user_id",
        "company_id",
    ]
    assert application_table.c.status_code.server_default.arg.text == "'saved'"


def test_application_skill_pair_is_unique_per_owner() -> None:
    association_table = ApplicationSkill.__table__

    assert set(association_table.primary_key.columns.keys()) == {
        "user_id",
        "application_id",
        "skill_id",
    }


def test_user_model_includes_optional_password_hash() -> None:
    password_hash = User.__table__.c.password_hash

    assert password_hash.type.length == 255
    assert password_hash.nullable
