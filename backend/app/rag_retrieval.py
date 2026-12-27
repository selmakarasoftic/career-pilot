import re
from dataclasses import dataclass
from typing import Any, Literal

from sqlalchemy import String, and_, func, literal, select, union_all
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.models import Application, PersonalNote


TEXT_SEARCH_CONFIG = "simple"
MAX_RETRIEVED_SOURCES = 5
HEADLINE_START = "__CAREERPILOT_RAG_MATCH_START_9F31__"
HEADLINE_END = "__CAREERPILOT_RAG_MATCH_END_9F31__"
HEADLINE_OPTIONS = (
    "MaxFragments=2,MinWords=5,MaxWords=25,"
    f"StartSel={HEADLINE_START},StopSel={HEADLINE_END}"
)


def _plain_excerpt(
    document: ColumnElement[str | None],
    search_query: ColumnElement[Any],
) -> ColumnElement[str]:
    headline = func.ts_headline(
        TEXT_SEARCH_CONFIG,
        document,
        search_query,
        HEADLINE_OPTIONS,
    )
    return func.replace(
        func.replace(headline, HEADLINE_START, ""),
        HEADLINE_END,
        "",
    )


@dataclass(frozen=True)
class RetrievedSource:
    source_type: Literal["job_description", "personal_note"]
    source_id: int
    application_id: int
    job_title: str
    excerpt: str
    score: float


def retrieve_sources(
    db: Session,
    user_id: int,
    question: str,
) -> list[RetrievedSource]:
    normalized_question = question.strip()
    if not normalized_question:
        return []

    query_terms = list(
        dict.fromkeys(re.findall(r"[^\W_]+", normalized_question, flags=re.UNICODE))
    )
    if not query_terms:
        return []

    search_query = func.plainto_tsquery(TEXT_SEARCH_CONFIG, query_terms[0])
    for term in query_terms[1:]:
        search_query = search_query.op("||")(
            func.plainto_tsquery(TEXT_SEARCH_CONFIG, term)
        )
    application_vector = func.to_tsvector(
        TEXT_SEARCH_CONFIG,
        func.coalesce(Application.description, ""),
    )
    note_vector = func.to_tsvector(
        TEXT_SEARCH_CONFIG,
        PersonalNote.content,
    )

    application_matches = select(
        literal("job_description", type_=String()).label("source_type"),
        Application.id.label("source_id"),
        Application.id.label("application_id"),
        Application.job_title.label("job_title"),
        _plain_excerpt(Application.description, search_query).label("excerpt"),
        func.ts_rank(application_vector, search_query).label("score"),
    ).where(
        Application.user_id == user_id,
        Application.description.is_not(None),
        application_vector.op("@@")(search_query),
    )

    note_matches = (
        select(
            literal("personal_note", type_=String()).label("source_type"),
            PersonalNote.id.label("source_id"),
            PersonalNote.application_id.label("application_id"),
            Application.job_title.label("job_title"),
            _plain_excerpt(PersonalNote.content, search_query).label("excerpt"),
            func.ts_rank(note_vector, search_query).label("score"),
        )
        .join(
            Application,
            and_(
                Application.id == PersonalNote.application_id,
                Application.user_id == PersonalNote.user_id,
            ),
        )
        .where(
            PersonalNote.user_id == user_id,
            Application.user_id == user_id,
            note_vector.op("@@")(search_query),
        )
    )

    matches = union_all(application_matches, note_matches).subquery("rag_sources")
    statement = (
        select(
            matches.c.source_type,
            matches.c.source_id,
            matches.c.application_id,
            matches.c.job_title,
            matches.c.excerpt,
            matches.c.score,
        )
        .order_by(
            matches.c.score.desc(),
            matches.c.source_type,
            matches.c.source_id,
        )
        .limit(MAX_RETRIEVED_SOURCES)
    )

    return [
        RetrievedSource(
            source_type=row.source_type,
            source_id=row.source_id,
            application_id=row.application_id,
            job_title=row.job_title,
            excerpt=row.excerpt,
            score=float(row.score),
        )
        for row in db.execute(statement)
    ]
