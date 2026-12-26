import os
import sys
import argparse

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.config import settings
from app.seed_data import seed_database


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("app", "test"), required=True)
    args = parser.parse_args()

    if args.target == "test":
        url = settings.require_test_database_url()
        expected_database = "careerpilot_test"
    else:
        url = make_url(settings.database_url)
        expected_database = "careerpilot"

    if url.database != expected_database:
        raise RuntimeError(
            f"{args.target} seeding must target {expected_database}"
        )

    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            connected_database = connection.scalar(
                text("SELECT current_database()")
            )
            if connected_database != expected_database:
                raise RuntimeError(
                    "Connected database does not match the seeding target"
                )
            seed_database(connection)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
