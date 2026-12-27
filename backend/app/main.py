from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.auth import router as auth_router
from app.applications import router as applications_router
from app.companies import router as companies_router
from app.interviews_deadlines import deadlines_router, interviews_router
from app.skills import application_skills_router, skills_router
from app.notes import router as notes_router
from app.rag import router as rag_router
from app.statuses import router as statuses_router

app = FastAPI(title="CareerPilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(companies_router)
app.include_router(applications_router)
app.include_router(interviews_router)
app.include_router(deadlines_router)
app.include_router(skills_router)
app.include_router(application_skills_router)
app.include_router(notes_router)
app.include_router(rag_router)
app.include_router(statuses_router)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    detail = [
        {
            "type": error["type"],
            "loc": (
                ["body"]
                if any(
                    str(part).lower() in {"password", "password_hash"}
                    for part in error["loc"]
                )
                else error["loc"]
            ),
            "msg": error["msg"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
