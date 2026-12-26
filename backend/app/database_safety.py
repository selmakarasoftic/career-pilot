from sqlalchemy import text
from sqlalchemy.engine import Connection


TEST_DATABASE_NAME = "careerpilot_test"


def verify_test_database(connection: Connection) -> None:
    database_name = connection.scalar(text("SELECT current_database()"))
    if database_name != TEST_DATABASE_NAME:
        raise RuntimeError(
            f"Destructive database operations require {TEST_DATABASE_NAME}"
        )


def is_destructive_schema_command(command_name: str | None) -> bool:
    return command_name in {"downgrade", "stamp"}
