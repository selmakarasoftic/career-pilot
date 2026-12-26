import os
import sys
import argparse

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.config import settings
from app.n8n_reminder_access import (
    REMINDER_ROLE,
    TEST_REMINDER_ROLE,
    provision_reminder_role,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("app", "test"), required=True)
    args = parser.parse_args()

    password = os.environ.get("N8N_REMINDER_ROLE_PASSWORD")
    if not password:
        raise RuntimeError(
            "N8N_REMINDER_ROLE_PASSWORD must be supplied out-of-band"
        )

    if args.target == "test":
        url = settings.require_test_database_url()
        expected_database = "careerpilot_test"
        role_name = TEST_REMINDER_ROLE
    else:
        url = make_url(settings.database_url)
        expected_database = "careerpilot"
        role_name = REMINDER_ROLE

    if url.database != expected_database:
        raise RuntimeError(
            f"{args.target} provisioning must target {expected_database}"
        )

    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            connected_database = connection.scalar(
                text("SELECT current_database()")
            )
            if connected_database != expected_database:
                raise RuntimeError(
                    "Connected database does not match the provisioning target"
                )
            provision_reminder_role(
                connection,
                password,
                role_name=role_name,
            )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
