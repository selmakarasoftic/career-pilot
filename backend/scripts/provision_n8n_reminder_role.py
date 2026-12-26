import os
import sys

from sqlalchemy import create_engine


BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.config import settings
from app.n8n_reminder_access import provision_reminder_role


def main() -> None:
    password = os.environ.get("N8N_REMINDER_ROLE_PASSWORD")
    if not password:
        raise RuntimeError(
            "N8N_REMINDER_ROLE_PASSWORD must be supplied out-of-band"
        )

    url = settings.require_test_database_url()
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            provision_reminder_role(connection, password)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
