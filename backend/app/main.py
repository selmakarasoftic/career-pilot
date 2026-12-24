from fastapi import FastAPI

from app.config import Settings


settings = Settings()

app = FastAPI(title="CareerPilot API")
