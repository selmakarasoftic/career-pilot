from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CompanyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    website: str | None = Field(default=None, max_length=2048)


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    website: str | None = Field(default=None, max_length=2048)


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    website: str | None = None


class ApplicationCreate(BaseModel):
    company_id: int
    status_code: Literal[
        "saved",
        "applied",
        "interviewing",
        "offer_received",
        "rejected",
        "withdrawn",
    ] = "saved"
    job_title: str = Field(min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=2048)
    description: str | None = None
    applied_at: date | None = None


class ApplicationUpdate(BaseModel):
    company_id: int | None = None
    status_code: Literal[
        "saved",
        "applied",
        "interviewing",
        "offer_received",
        "rejected",
        "withdrawn",
    ] | None = None
    job_title: str | None = Field(default=None, min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=2048)
    description: str | None = None
    applied_at: date | None = None


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    status_code: str
    job_title: str
    job_url: str | None = None
    description: str | None = None
    applied_at: date | None = None


class InterviewCreate(BaseModel):
    application_id: int
    scheduled_at: datetime
    status: Literal["scheduled", "completed", "cancelled"] = "scheduled"
    interview_type: str | None = Field(default=None, max_length=128)
    location: str | None = Field(default=None, max_length=512)
    meeting_url: str | None = Field(default=None, max_length=2048)


class InterviewUpdate(BaseModel):
    application_id: int | None = None
    scheduled_at: datetime | None = None
    status: Literal["scheduled", "completed", "cancelled"] | None = None
    interview_type: str | None = Field(default=None, max_length=128)
    location: str | None = Field(default=None, max_length=512)
    meeting_url: str | None = Field(default=None, max_length=2048)


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    scheduled_at: datetime
    status: str
    interview_type: str | None = None
    location: str | None = None
    meeting_url: str | None = None


class DeadlineCreate(BaseModel):
    application_id: int
    title: str = Field(min_length=1, max_length=255)
    due_at: datetime
    description: str | None = None


class DeadlineUpdate(BaseModel):
    application_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    due_at: datetime | None = None
    description: str | None = None


class DeadlineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    title: str
    due_at: datetime
    description: str | None = None


class SkillCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)


class SkillUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class PersonalNoteCreate(BaseModel):
    application_id: int
    content: str = Field(min_length=1)


class PersonalNoteUpdate(BaseModel):
    application_id: int | None = None
    content: str | None = Field(default=None, min_length=1)


class PersonalNoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    content: str


class RagAskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def require_non_whitespace_question(cls, question: str) -> str:
        if not question.strip():
            raise ValueError("Question must contain non-whitespace text")
        return question.strip()


class RagSourceResponse(BaseModel):
    source_type: Literal["job_description", "personal_note"]
    source_id: int
    application_id: int
    job_title: str
    excerpt: str


class RagAskResponse(BaseModel):
    answer: str
    sources: list[RagSourceResponse]


class ApplicationSkillCreate(BaseModel):
    application_id: int
    skill_id: int


class ApplicationSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    application_id: int
    skill_id: int


class ApplicationStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    label: str
    display_order: int
