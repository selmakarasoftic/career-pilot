from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.crud import get_owned_or_404
from app.database import get_db
from app.models import Application, Deadline, Interview, User
from app.schemas import (
    DeadlineCreate,
    DeadlineResponse,
    DeadlineUpdate,
    InterviewCreate,
    InterviewResponse,
    InterviewUpdate,
)


interviews_router = APIRouter(prefix="/api/interviews", tags=["interviews"])
deadlines_router = APIRouter(prefix="/api/deadlines", tags=["deadlines"])


def _validate_required_updates(
    updates: dict,
    required_fields: tuple[str, ...],
) -> None:
    for field in required_fields:
        if field in updates and updates[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )


@interviews_router.get("", response_model=list[InterviewResponse])
def list_interviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Interview]:
    return list(
        db.scalars(
            select(Interview)
            .where(Interview.user_id == current_user.id)
            .order_by(Interview.id)
        )
    )


@interviews_router.post(
    "",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_interview(
    payload: InterviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Interview:
    get_owned_or_404(db, Application, payload.application_id, current_user.id)
    interview = Interview(
        user_id=current_user.id,
        application_id=payload.application_id,
        scheduled_at=payload.scheduled_at,
        status=payload.status,
        interview_type=payload.interview_type,
        location=payload.location,
        meeting_url=payload.meeting_url,
    )
    db.add(interview)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Interview data violates a database constraint",
        ) from None
    db.refresh(interview)
    return interview


@interviews_router.get("/{interview_id}", response_model=InterviewResponse)
def get_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Interview:
    return get_owned_or_404(db, Interview, interview_id, current_user.id)


@interviews_router.put("/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: int,
    payload: InterviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Interview:
    interview = get_owned_or_404(db, Interview, interview_id, current_user.id)
    updates = payload.model_dump(exclude_unset=True)
    _validate_required_updates(
        updates,
        ("application_id", "scheduled_at", "status"),
    )
    if "application_id" in updates:
        get_owned_or_404(
            db,
            Application,
            updates["application_id"],
            current_user.id,
        )
    for field, value in updates.items():
        setattr(interview, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Interview data violates a database constraint",
        ) from None
    db.refresh(interview)
    return interview


@interviews_router.delete(
    "/{interview_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    interview = get_owned_or_404(db, Interview, interview_id, current_user.id)
    db.delete(interview)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@deadlines_router.get("", response_model=list[DeadlineResponse])
def list_deadlines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Deadline]:
    return list(
        db.scalars(
            select(Deadline)
            .where(Deadline.user_id == current_user.id)
            .order_by(Deadline.id)
        )
    )


@deadlines_router.post(
    "",
    response_model=DeadlineResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_deadline(
    payload: DeadlineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Deadline:
    get_owned_or_404(db, Application, payload.application_id, current_user.id)
    deadline = Deadline(
        user_id=current_user.id,
        application_id=payload.application_id,
        title=payload.title,
        due_at=payload.due_at,
        description=payload.description,
    )
    db.add(deadline)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Deadline data violates a database constraint",
        ) from None
    db.refresh(deadline)
    return deadline


@deadlines_router.get("/{deadline_id}", response_model=DeadlineResponse)
def get_deadline(
    deadline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Deadline:
    return get_owned_or_404(db, Deadline, deadline_id, current_user.id)


@deadlines_router.put("/{deadline_id}", response_model=DeadlineResponse)
def update_deadline(
    deadline_id: int,
    payload: DeadlineUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Deadline:
    deadline = get_owned_or_404(db, Deadline, deadline_id, current_user.id)
    updates = payload.model_dump(exclude_unset=True)
    _validate_required_updates(
        updates,
        ("application_id", "title", "due_at"),
    )
    if "application_id" in updates:
        get_owned_or_404(
            db,
            Application,
            updates["application_id"],
            current_user.id,
        )
    for field, value in updates.items():
        setattr(deadline, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Deadline data violates a database constraint",
        ) from None
    db.refresh(deadline)
    return deadline


@deadlines_router.delete(
    "/{deadline_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_deadline(
    deadline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    deadline = get_owned_or_404(db, Deadline, deadline_id, current_user.id)
    db.delete(deadline)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
