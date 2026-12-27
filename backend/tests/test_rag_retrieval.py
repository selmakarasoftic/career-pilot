from uuid import uuid4

import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Application, Company, PersonalNote, User
from app.rag_retrieval import retrieve_sources


@pytest.fixture
def retrieval_session():
    engine = create_engine(settings.require_test_database_url())
    session = Session(engine)
    user_ids: list[int] = []
    try:
        yield session, user_ids
    finally:
        session.rollback()
        session.close()
        if user_ids:
            with engine.begin() as connection:
                connection.execute(delete(User).where(User.id.in_(user_ids)))
        engine.dispose()


def create_user(db: Session, user_ids: list[int]) -> User:
    user = User(email=f"rag-retrieval-{uuid4()}@example.test")
    db.add(user)
    db.flush()
    user_ids.append(user.id)
    return user


def create_application(
    db: Session,
    user: User,
    *,
    job_title: str,
    description: str,
) -> Application:
    company = Company(
        user_id=user.id,
        name=f"RAG company {uuid4()}",
    )
    db.add(company)
    db.flush()

    application = Application(
        user_id=user.id,
        company_id=company.id,
        status_code="saved",
        job_title=job_title,
        description=description,
    )
    db.add(application)
    db.flush()
    return application


def test_retrieve_sources_finds_descriptions_and_notes(retrieval_session):
    db, user_ids = retrieval_session
    owner = create_user(db, user_ids)
    application = create_application(
        db,
        owner,
        job_title="Observability Engineer",
        description="Build Python observability pipelines for distributed systems.",
    )
    note = PersonalNote(
        user_id=owner.id,
        application_id=application.id,
        content="Discuss Python observability and distributed tracing.",
    )
    db.add(note)
    db.commit()

    sources = retrieve_sources(db, owner.id, "Python observability")

    assert {source.source_type for source in sources} == {
        "job_description",
        "personal_note",
    }
    by_type = {source.source_type: source for source in sources}
    assert by_type["job_description"].source_id == application.id
    assert by_type["job_description"].application_id == application.id
    assert by_type["personal_note"].source_id == note.id
    assert by_type["personal_note"].application_id == application.id
    assert all(source.job_title == "Observability Engineer" for source in sources)
    assert all("Python" in source.excerpt for source in sources)
    assert all(
        "<b>" not in source.excerpt and "</b>" not in source.excerpt
        for source in sources
    )


def test_retrieve_sources_is_user_scoped_and_returns_no_unmatched_rows(
    retrieval_session,
):
    db, user_ids = retrieval_session
    owner = create_user(db, user_ids)
    other_user = create_user(db, user_ids)
    owned_application = create_application(
        db,
        owner,
        job_title="Owner Researcher",
        description="Investigate xenon spectrometry systems.",
    )
    foreign_application = create_application(
        db,
        other_user,
        job_title="Foreign Researcher",
        description="Investigate xenon spectrometry systems.",
    )
    db.commit()

    sources = retrieve_sources(db, owner.id, "xenon spectrometry")

    assert len(sources) == 1
    assert sources[0].application_id == owned_application.id
    assert sources[0].source_id == owned_application.id
    assert sources[0].application_id != foreign_application.id
    assert retrieve_sources(db, owner.id, "unmatched query zyzzyva") == []
    assert retrieve_sources(db, owner.id, "   ") == []


def test_retrieve_sources_orders_matches_by_full_text_rank(retrieval_session):
    db, user_ids = retrieval_session
    owner = create_user(db, user_ids)
    application = create_application(
        db,
        owner,
        job_title="Search Engineer",
        description="quasar",
    )
    note = PersonalNote(
        user_id=owner.id,
        application_id=application.id,
        content="quasar quasar quasar quasar",
    )
    db.add(note)
    db.commit()

    sources = retrieve_sources(db, owner.id, "quasar")

    assert [source.source_type for source in sources] == [
        "personal_note",
        "job_description",
    ]
    assert sources[0].score > sources[1].score


def test_retrieve_sources_uses_updated_description_and_note_text(retrieval_session):
    db, user_ids = retrieval_session
    owner = create_user(db, user_ids)
    application = create_application(
        db,
        owner,
        job_title="Platform Engineer",
        description="Legacy cobalt networking requirements.",
    )
    note = PersonalNote(
        user_id=owner.id,
        application_id=application.id,
        content="Legacy cobalt interview preparation.",
    )
    db.add(note)
    db.commit()

    application.description = "Current violet observability requirements."
    note.content = "Current violet system design preparation."
    db.commit()

    updated_sources = retrieve_sources(db, owner.id, "violet")

    assert {source.source_type for source in updated_sources} == {
        "job_description",
        "personal_note",
    }
    assert retrieve_sources(db, owner.id, "cobalt") == []


def test_retrieve_sources_excludes_other_users_personal_notes(retrieval_session):
    db, user_ids = retrieval_session
    owner = create_user(db, user_ids)
    other_user = create_user(db, user_ids)
    owned_application = create_application(
        db,
        owner,
        job_title="Owner Researcher",
        description="Unrelated owner application description.",
    )
    foreign_application = create_application(
        db,
        other_user,
        job_title="Foreign Researcher",
        description="Unrelated foreign application description.",
    )
    owned_note = PersonalNote(
        user_id=owner.id,
        application_id=owned_application.id,
        content="Ultranebula optical calibration for owner instrument.",
    )
    foreign_note = PersonalNote(
        user_id=other_user.id,
        application_id=foreign_application.id,
        content="Ultranebula optical calibration for foreign instrument.",
    )
    db.add_all([owned_note, foreign_note])
    db.commit()

    sources = retrieve_sources(db, owner.id, "ultranebula optical calibration")

    assert len(sources) == 1
    assert sources[0].source_type == "personal_note"
    assert sources[0].source_id == owned_note.id
    assert sources[0].application_id == owned_application.id
    assert sources[0].source_id != foreign_note.id
    assert sources[0].application_id != foreign_application.id
