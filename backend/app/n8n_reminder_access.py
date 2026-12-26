from sqlalchemy import text
from sqlalchemy.engine import Connection


REMINDER_ROLE = "careerpilot_n8n_reminder"
REMINDER_VIEW = "upcoming_interview_reminders"


def provision_reminder_role(
    connection: Connection,
    password: str,
    role_name: str = REMINDER_ROLE,
) -> None:
    database_name = connection.scalar(text("SELECT current_database()"))
    if database_name != "careerpilot_test":
        raise RuntimeError(
            "n8n reminder role provisioning requires careerpilot_test"
        )

    role_exists = connection.scalar(
        text("SELECT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :role_name)"),
        {"role_name": role_name},
    )

    password_literal = connection.scalar(
        text("SELECT quote_literal(:password)"),
        {"password": password},
    )

    if role_exists:
        connection.exec_driver_sql(
            f"""
            ALTER ROLE "{role_name}"
            LOGIN
            NOSUPERUSER
            NOCREATEDB
            NOCREATEROLE
            NOINHERIT
            NOREPLICATION
            NOBYPASSRLS
            PASSWORD {password_literal}
            """
        )
    else:
        connection.exec_driver_sql(
            f"""
            CREATE ROLE "{role_name}"
            LOGIN
            NOSUPERUSER
            NOCREATEDB
            NOCREATEROLE
            NOINHERIT
            NOREPLICATION
            NOBYPASSRLS
            PASSWORD {password_literal}
            """
        )

    membership_names = connection.execute(
        text(
            """
            SELECT parent.rolname
            FROM pg_auth_members AS members
            JOIN pg_roles AS parent ON parent.oid = members.roleid
            JOIN pg_roles AS child ON child.oid = members.member
            WHERE child.rolname = :role_name
            """
        ),
        {"role_name": role_name},
    ).scalars()

    for parent_name in membership_names:
        connection.exec_driver_sql(
            f'REVOKE "{parent_name}" FROM "{role_name}"'
        )

    connection.exec_driver_sql(
        f'REVOKE ALL ON DATABASE "{database_name}" FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        f'GRANT CONNECT ON DATABASE "{database_name}" TO "{role_name}"'
    )

    connection.exec_driver_sql(
        f'REVOKE ALL ON SCHEMA public FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        f'REVOKE ALL ON SCHEMA public FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'GRANT USAGE ON SCHEMA public TO "{role_name}"'
    )

    connection.exec_driver_sql(
        f'REVOKE ALL ON ALL TABLES IN SCHEMA public FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        f'REVOKE ALL ON TABLES FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        'REVOKE ALL ON TABLES FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        f'REVOKE ALL ON SEQUENCES FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        'REVOKE ALL ON SEQUENCES FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        f'REVOKE ALL ON FUNCTIONS FROM "{role_name}"'
    )
    connection.exec_driver_sql(
        'ALTER DEFAULT PRIVILEGES IN SCHEMA public '
        'REVOKE ALL ON FUNCTIONS FROM PUBLIC'
    )
    connection.exec_driver_sql(
        f'GRANT SELECT ON TABLE "{REMINDER_VIEW}" TO "{role_name}"'
    )
