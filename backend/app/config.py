from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.exc import ArgumentError
from sqlalchemy.engine import URL, make_url


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://localhost/careerpilot"
    test_database_url: str | None = None
    cors_origins: str = "http://localhost:5173"
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_access_token_minutes: int = 30
    groq_api_key: SecretStr | None = None
    groq_model: str = "openai/gpt-oss-20b"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def require_test_database_url(self) -> URL:
        if self.test_database_url is None:
            raise RuntimeError("TEST_DATABASE_URL must be configured explicitly")

        try:
            url = make_url(self.test_database_url)
        except ArgumentError:
            raise RuntimeError("TEST_DATABASE_URL is invalid") from None

        if url.database != "careerpilot_test":
            raise RuntimeError(
                "TEST_DATABASE_URL must target the careerpilot_test database"
            )

        return url


settings = Settings()
