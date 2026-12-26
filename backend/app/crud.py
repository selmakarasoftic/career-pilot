from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session


def get_owned_or_404(
    db: Session,
    model: type[Any],
    record_id: int,
    user_id: int,
) -> Any:
    record = db.scalar(
        select(model).where(
            model.id == record_id,
            model.user_id == user_id,
        )
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found",
        )
    return record
