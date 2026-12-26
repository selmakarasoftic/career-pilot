import re

from sqlalchemy import text
from sqlalchemy.engine import Connection


REMINDER_ROLE = "careerpilot_n8n_reminder"
TEST_REMINDER_ROLE = "careerpilot_n8n_reminder_test"
REMINDER_VIEW = "upcoming_interview_reminders"
IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def quote_identifier(identifier: str) -> str:
    if not IDENTIFIER_PATTERN.fullmatch(identifier):
        raise RuntimeError("SQL identifier contains unsupported characters")
    return f'"{identifier}"'


def provision_reminder_role(
    connection: Connection,
    password: str,
    role_name: str = REMINDER_ROLE,
) -> None:
    role_identifier = quote_identifier(role_name)
    database_name = connection.scalar(text("SELECT current_database()"))
    if database_name not in {"careerpilot", "careerpilot_test"}:
        raise RuntimeError(
            "n8n reminder role provisioning requires careerpilot or careerpilot_test"
        )

    view_exists = connection.scalar(
        text(
            """
            SELECT EXISTS (
                SELECT 1 FROM pg_views
                WHERE schemaname = 'public' AND viewname = :view_name
            )
            """
        ),
        {"view_name": REMINDER_VIEW},
    )
    if not view_exists:
        raise RuntimeError(f"Reminder view public.{REMINDER_VIEW} does not exist")

    public_relation_privileges = connection.execute(
        text(
            """
            SELECT c.relname
            FROM pg_class AS c
            JOIN pg_namespace AS n ON n.oid = c.relnamespace
            JOIN LATERAL aclexplode(
                COALESCE(
                    c.relacl,
                    acldefault(
                        CASE WHEN c.relkind = 'S' THEN 's' ELSE 'r' END::"char",
                        c.relowner
                    )
                )
            )
                AS acl ON acl.grantee = 0
            WHERE n.nspname = 'public'
              AND c.relkind IN ('r', 'p', 'v', 'm', 'S')
              AND acl.privilege_type IN (
                  'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'TRUNCATE',
                  'REFERENCES', 'TRIGGER'
              )
            GROUP BY c.relname
            """
        )
    ).scalars()
    public_relations = list(public_relation_privileges)
    if public_relations:
        raise RuntimeError(
            "PUBLIC has privileges on relations: "
            + ", ".join(sorted(public_relations))
        )

    public_schema_create = connection.scalar(
        text(
            """
            SELECT EXISTS (
                SELECT 1
                FROM pg_namespace AS n
                JOIN LATERAL aclexplode(COALESCE(n.nspacl, acldefault('n', n.nspowner)))
                    AS acl ON acl.grantee = 0
                WHERE n.nspname = 'public'
                  AND acl.privilege_type = 'CREATE'
            )
            """
        )
    )
    if public_schema_create:
        raise RuntimeError("PUBLIC has CREATE privilege on the public schema")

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
            ALTER ROLE {role_identifier}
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
            CREATE ROLE {role_identifier}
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
            f"REVOKE {quote_identifier(str(parent_name))} FROM {role_identifier}"
        )

    connection.exec_driver_sql(
        f"REVOKE ALL ON DATABASE {quote_identifier(database_name)} "
        f"FROM {role_identifier}"
    )
    connection.exec_driver_sql(
        f"GRANT CONNECT ON DATABASE {quote_identifier(database_name)} "
        f"TO {role_identifier}"
    )

    connection.exec_driver_sql(
        f'REVOKE CREATE ON SCHEMA public FROM {role_identifier}'
    )
    connection.exec_driver_sql(
        f'GRANT USAGE ON SCHEMA public TO {role_identifier}'
    )

    connection.exec_driver_sql(
        f'REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role_identifier}'
    )
    connection.exec_driver_sql(
        f'REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {role_identifier}'
    )
    connection.exec_driver_sql(
        f"GRANT SELECT ON TABLE public.{quote_identifier(REMINDER_VIEW)} "
        f"TO {role_identifier}"
    )
