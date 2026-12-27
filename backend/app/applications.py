from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application_service import (
    ApplicationStatusCode,
    create_application as create_owned_application,
    get_owned_company,
    list_applications as list_owned_applications,
)
from app.auth import get_current_user
from app.crud import get_owned_or_404
from app.database import get_db
from app.models import Application, User
from app.schemas import ApplicationCreate, ApplicationResponse, ApplicationUpdate


router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    company_id: int | None = None,
    status_code: ApplicationStatusCode | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Application]:
    return list_owned_applications(
        db,
        current_user.id,
        company_id,
        status_code,
    )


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
    return create_owned_application(db, payload, current_user.id)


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
        get_owned_company(db, updates["company_id"], current_user.id)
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
