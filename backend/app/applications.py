from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.crud import get_owned_or_404
from app.database import get_db
from app.models import Application, Company, User
from app.schemas import ApplicationCreate, ApplicationResponse, ApplicationUpdate


router = APIRouter(prefix="/api/applications", tags=["applications"])


def _get_owned_company(db: Session, company_id: int, user_id: int) -> Company:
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


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    company_id: int | None = None,
    status_code: Literal[
        "saved",
        "applied",
        "interviewing",
        "offer_received",
        "rejected",
        "withdrawn",
    ]
    | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Application]:
    query = select(Application).where(Application.user_id == current_user.id)
    if company_id is not None:
        _get_owned_company(db, company_id, current_user.id)
        query = query.where(Application.company_id == company_id)
    if status_code is not None:
        query = query.where(Application.status_code == status_code)
    return list(db.scalars(query.order_by(Application.id)))


@router.post(
    "",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Application:
    _get_owned_company(db, payload.company_id, current_user.id)
    application = Application(
        user_id=current_user.id,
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


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Application:
    return get_owned_or_404(
        db,
        Application,
        application_id,
        current_user.id,
    )


@router.put("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Application:
    application = get_owned_or_404(
        db,
        Application,
        application_id,
        current_user.id,
    )
    updates = payload.model_dump(exclude_unset=True)
    for required_field in ("company_id", "status_code", "job_title"):
        if required_field in updates and updates[required_field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{required_field} cannot be null",
            )
    if "company_id" in updates:
        _get_owned_company(db, updates["company_id"], current_user.id)
    for field, value in updates.items():
        setattr(application, field, value)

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


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    application = get_owned_or_404(
        db,
        Application,
        application_id,
        current_user.id,
    )
    db.delete(application)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
