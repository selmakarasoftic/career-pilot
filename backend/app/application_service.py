from typing import Literal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Application, Company
from app.schemas import ApplicationCreate


ApplicationStatusCode = Literal[
    "saved",
    "applied",
    "interviewing",
    "offer_received",
    "rejected",
    "withdrawn",
]


def get_owned_company(
    db: Session,
    company_id: int,
    user_id: int,
) -> Company:
    company = db.scalar(
        select(Company).where(
            Company.id == company_id,
            Company.user_id == user_id,
        )
    )
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found",
        )
    return company


def list_applications(
    db: Session,
    user_id: int,
    company_id: int | None = None,
    status_code: ApplicationStatusCode | None = None,
) -> list[Application]:
    query = select(Application).where(Application.user_id == user_id)
    if company_id is not None:
        get_owned_company(db, company_id, user_id)
        query = query.where(Application.company_id == company_id)
    if status_code is not None:
        query = query.where(Application.status_code == status_code)
    return list(db.scalars(query.order_by(Application.id)))


def create_application(
    db: Session,
    payload: ApplicationCreate,
    user_id: int,
) -> Application:
    get_owned_company(db, payload.company_id, user_id)
    application = Application(
        user_id=user_id,
        company_id=payload.company_id,
        status_code=payload.status_code,
        job_title=payload.job_title,
        job_url=payload.job_url,
        description=payload.description,
        applied_at=payload.applied_at,
    )
    db.add(application)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Application data violates a database constraint",
        ) from None
    db.refresh(application)
    return application
