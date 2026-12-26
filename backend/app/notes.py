from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.crud import get_owned_or_404
from app.database import get_db
from app.models import Application, PersonalNote, User
from app.schemas import PersonalNoteCreate, PersonalNoteResponse, PersonalNoteUpdate


router = APIRouter(prefix="/api/notes", tags=["personal notes"])


@router.get("", response_model=list[PersonalNoteResponse])
def list_notes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[PersonalNote]:
    return list(
        db.scalars(
            select(PersonalNote)
            .where(PersonalNote.user_id == current_user.id)
            .order_by(PersonalNote.id)
        )
    )


@router.post(
    "",
    response_model=PersonalNoteResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_note(
    payload: PersonalNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PersonalNote:
    get_owned_or_404(db, Application, payload.application_id, current_user.id)
    note = PersonalNote(
        user_id=current_user.id,
        application_id=payload.application_id,
        content=payload.content,
    )
    db.add(note)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Note data violates a database constraint",
        ) from None
    db.refresh(note)
    return note


@router.get("/{note_id}", response_model=PersonalNoteResponse)
def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PersonalNote:
    return get_owned_or_404(db, PersonalNote, note_id, current_user.id)


@router.put("/{note_id}", response_model=PersonalNoteResponse)
def update_note(
    note_id: int,
    payload: PersonalNoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PersonalNote:
    note = get_owned_or_404(db, PersonalNote, note_id, current_user.id)
    updates = payload.model_dump(exclude_unset=True)
    for field in ("application_id", "content"):
        if field in updates and updates[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )
    if "application_id" in updates:
        get_owned_or_404(
            db,
            Application,
            updates["application_id"],
            current_user.id,
        )
    for field, value in updates.items():
        setattr(note, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Note data violates a database constraint",
        ) from None
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    note = get_owned_or_404(db, PersonalNote, note_id, current_user.id)
    db.delete(note)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
