from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import ApplicationStatus, User
from app.schemas import ApplicationStatusResponse


router = APIRouter(prefix="/api/statuses", tags=["statuses"])


@router.get("", response_model=list[ApplicationStatusResponse])
def list_statuses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ApplicationStatus]:
    return list(
        db.scalars(
            select(ApplicationStatus).order_by(ApplicationStatus.display_order)
        )
    )
