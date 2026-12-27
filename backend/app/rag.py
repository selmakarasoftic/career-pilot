from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import User
from app.rag_generation import (
    AnswerProviderError,
    AnswerProviderNotConfigured,
    generate_answer,
)
from app.rag_retrieval import retrieve_sources
from app.schemas import RagAskRequest, RagAskResponse, RagSourceResponse


router = APIRouter(prefix="/api/rag", tags=["RAG"])
NO_SOURCE_ANSWER = (
    "I couldn't find relevant information in your job descriptions or personal notes "
    "to answer that question."
)


@router.post("/ask", response_model=RagAskResponse)
def ask(
    payload: RagAskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RagAskResponse:
    sources = retrieve_sources(db, current_user.id, payload.question)
    if not sources:
        return RagAskResponse(answer=NO_SOURCE_ANSWER, sources=[])

    try:
        answer = generate_answer(payload.question, sources)
    except AnswerProviderNotConfigured:
        raise HTTPException(
            status_code=503,
            detail="RAG answer provider is not configured",
        ) from None
    except AnswerProviderError:
        raise HTTPException(
            status_code=502,
            detail="RAG answer provider failed",
        ) from None

    return RagAskResponse(
        answer=answer,
        sources=[
            RagSourceResponse(
                source_type=source.source_type,
                source_id=source.source_id,
                application_id=source.application_id,
                job_title=source.job_title,
                excerpt=source.excerpt,
            )
            for source in sources
        ],
    )
