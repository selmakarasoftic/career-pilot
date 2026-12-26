import os
import sys

from sqlalchemy import create_engine


BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.config import settings
from app.seed_data import seed_database


def main() -> None:
    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            seed_database(connection)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
