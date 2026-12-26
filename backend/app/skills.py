from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.crud import get_owned_or_404
from app.database import get_db
from app.models import Application, ApplicationSkill, Skill, User
from app.schemas import (
    ApplicationSkillCreate,
    ApplicationSkillResponse,
    SkillCreate,
    SkillResponse,
    SkillUpdate,
)


skills_router = APIRouter(prefix="/api/skills", tags=["skills"])
application_skills_router = APIRouter(
    prefix="/api/application-skills",
    tags=["application skills"],
)


@skills_router.get("", response_model=list[SkillResponse])
def list_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Skill]:
    return list(
        db.scalars(
            select(Skill)
            .where(Skill.user_id == current_user.id)
            .order_by(Skill.id)
        )
    )


@skills_router.post(
    "",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_skill(
    payload: SkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Skill:
    skill = Skill(user_id=current_user.id, name=payload.name)
    db.add(skill)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Skill name already exists",
        ) from None
    db.refresh(skill)
    return skill


@skills_router.get("/{skill_id}", response_model=SkillResponse)
def get_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Skill:
    return get_owned_or_404(db, Skill, skill_id, current_user.id)


@skills_router.put("/{skill_id}", response_model=SkillResponse)
def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Skill:
    skill = get_owned_or_404(db, Skill, skill_id, current_user.id)
    if "name" in payload.model_fields_set:
        if payload.name is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="name cannot be null",
            )
        skill.name = payload.name
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Skill name already exists",
        ) from None
    db.refresh(skill)
    return skill


@skills_router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    skill = get_owned_or_404(db, Skill, skill_id, current_user.id)
    db.delete(skill)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@application_skills_router.get(
    "",
    response_model=list[ApplicationSkillResponse],
)
def list_application_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ApplicationSkill]:
    return list(
        db.scalars(
            select(ApplicationSkill)
            .where(ApplicationSkill.user_id == current_user.id)
            .order_by(
                ApplicationSkill.application_id,
                ApplicationSkill.skill_id,
            )
        )
    )


@application_skills_router.post(
    "",
    response_model=ApplicationSkillResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_application_skill(
    payload: ApplicationSkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplicationSkill:
    get_owned_or_404(
        db,
        Application,
        payload.application_id,
        current_user.id,
    )
    get_owned_or_404(db, Skill, payload.skill_id, current_user.id)

    association = ApplicationSkill(
        user_id=current_user.id,
        application_id=payload.application_id,
        skill_id=payload.skill_id,
    )
    db.add(association)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Application-skill association already exists",
        ) from None
    return association


@application_skills_router.delete(
    "/{application_id}/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_application_skill(
    application_id: int,
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    get_owned_or_404(db, Application, application_id, current_user.id)
    get_owned_or_404(db, Skill, skill_id, current_user.id)
    association = db.scalar(
        select(ApplicationSkill).where(
            ApplicationSkill.user_id == current_user.id,
            ApplicationSkill.application_id == application_id,
            ApplicationSkill.skill_id == skill_id,
        )
    )
    if association is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found",
        )
    db.delete(association)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
