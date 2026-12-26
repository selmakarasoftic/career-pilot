from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest

from app.config import Settings
from app.database_safety import (
    is_destructive_schema_command,
    verify_test_database,
)


BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_test_database_url_must_be_explicit() -> None:
    settings = Settings(test_database_url=None)

    with pytest.raises(RuntimeError, match="TEST_DATABASE_URL must be configured"):
        settings.require_test_database_url()


@pytest.mark.parametrize("database_name", ["careerpilot", "unrelated"])
def test_test_database_url_rejects_non_test_database(database_name: str) -> None:
    settings = Settings(
        test_database_url=f"postgresql+psycopg://localhost/{database_name}"
    )

    with pytest.raises(RuntimeError, match="must target the careerpilot_test"):
        settings.require_test_database_url()


def test_test_database_url_accepts_careerpilot_test() -> None:
    settings = Settings(
        test_database_url="postgresql+psycopg://localhost/careerpilot_test"
    )

    assert settings.require_test_database_url().database == "careerpilot_test"


@pytest.mark.parametrize("database_name", ["careerpilot", "unrelated"])
def test_destructive_safety_check_rejects_other_connected_databases(
    database_name: str,
) -> None:
    connection = Mock()
    connection.scalar.return_value = database_name

    with pytest.raises(RuntimeError, match="require careerpilot_test"):
        verify_test_database(connection)


@pytest.mark.parametrize(
    ("command", "revision"),
    [("downgrade", "base"), ("stamp", "head")],
)
def test_alembic_destructive_changes_require_explicit_test_target(
    command: str, revision: str
) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "alembic",
            "-x",
            "target=app",
            command,
            revision,
        ],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "require '-x target=test'" in result.stderr


@pytest.mark.parametrize("command", ["downgrade", "stamp"])
def test_destructive_command_classification(command: str) -> None:
    assert is_destructive_schema_command(command)


def test_upgrade_is_not_destructive_command() -> None:
    assert not is_destructive_schema_command("upgrade")
