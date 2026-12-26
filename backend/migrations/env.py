from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.pool import NullPool

from app.config import settings
from app.database_safety import (
    is_destructive_schema_command,
    verify_test_database,
)
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_target() -> tuple[URL, str]:
    target = context.get_x_argument(as_dictionary=True).get("target", "app")
    if target == "test":
        return settings.require_test_database_url(), target
    if target == "app":
        return make_url(settings.database_url), target
    raise RuntimeError("Alembic target must be either 'app' or 'test'")


def get_command_name() -> str | None:
    command_info = getattr(config.cmd_opts, "cmd", None)
    command = command_info[0] if command_info else None
    return command.__name__ if command is not None else None


def run_migrations_online() -> None:
    url, target = get_database_target()
    command_name = get_command_name()
    if is_destructive_schema_command(command_name) and target != "test":
        raise RuntimeError(
            "Alembic downgrade and stamp require '-x target=test'"
        )

    connectable = create_engine(url, poolclass=NullPool)
    try:
        with connectable.begin() as connection:
            connected_database = connection.scalar(
                text("SELECT current_database()")
            )
            if url.database is not None and connected_database != url.database:
                raise RuntimeError(
                    "Connected database does not match the configured database"
                )
            if target == "test":
                verify_test_database(connection)

            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        connectable.dispose()


if context.is_offline_mode():
    raise RuntimeError(
        "Offline migrations are disabled; use a verified database connection"
    )
run_migrations_online()
