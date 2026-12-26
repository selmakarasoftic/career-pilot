"""create CareerPilot database schema

Revision ID: b51583789ca2
Revises:
Create Date: 2026-12-26 02:31:27.412718

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "b51583789ca2"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "application_statuses",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("label", sa.String(length=64), nullable=False),
        sa.Column("display_order", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("display_order > 0", name="ck_application_status_order"),
        sa.PrimaryKeyConstraint("code"),
        sa.UniqueConstraint("display_order"),
        sa.UniqueConstraint("label"),
    )
    op.bulk_insert(
        sa.table(
            "application_statuses",
            sa.column("code", sa.String(length=32)),
            sa.column("label", sa.String(length=64)),
            sa.column("display_order", sa.SmallInteger()),
        ),
        [
            {"code": "saved", "label": "Saved", "display_order": 1},
            {"code": "applied", "label": "Applied", "display_order": 2},
            {"code": "interviewing", "label": "Interviewing", "display_order": 3},
            {
                "code": "offer_received",
                "label": "Offer Received",
                "display_order": 4,
            },
            {"code": "rejected", "label": "Rejected", "display_order": 5},
            {"code": "withdrawn", "label": "Withdrawn", "display_order": 6},
        ],
    )
    op.create_table(
        "companies",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("website", sa.String(length=2048), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "id", name="uq_companies_user_id_id"),
        sa.UniqueConstraint("user_id", "name", name="uq_companies_user_id_name"),
    )
    op.create_table(
        "applications",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("company_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "status_code",
            sa.String(length=32),
            server_default=sa.text("'saved'"),
            nullable=False,
        ),
        sa.Column("job_title", sa.String(length=255), nullable=False),
        sa.Column("job_url", sa.String(length=2048), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("applied_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["status_code"], ["application_statuses.code"]
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "company_id"],
            ["companies.user_id", "companies.id"],
            name="fk_applications_user_company",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "id", name="uq_applications_user_id_id"),
    )
    op.create_index(
        "ix_applications_user_company",
        "applications",
        ["user_id", "company_id"],
    )
    op.create_index(
        "ix_applications_status_code", "applications", ["status_code"]
    )
    op.create_table(
        "interviews",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("application_id", sa.BigInteger(), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            server_default=sa.text("'scheduled'"),
            nullable=False,
        ),
        sa.Column("interview_type", sa.String(length=128), nullable=True),
        sa.Column("location", sa.String(length=512), nullable=True),
        sa.Column("meeting_url", sa.String(length=2048), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')",
            name="ck_interviews_status",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "application_id"],
            ["applications.user_id", "applications.id"],
            name="fk_interviews_user_application",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_interviews_status_scheduled_at",
        "interviews",
        ["status", "scheduled_at"],
    )
    op.create_table(
        "deadlines",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("application_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "application_id"],
            ["applications.user_id", "applications.id"],
            name="fk_deadlines_user_application",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_deadlines_user_due_at", "deadlines", ["user_id", "due_at"]
    )
    op.create_table(
        "skills",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "id", name="uq_skills_user_id_id"),
        sa.UniqueConstraint("user_id", "name", name="uq_skills_user_id_name"),
    )
    op.create_table(
        "application_skills",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("application_id", sa.BigInteger(), nullable=False),
        sa.Column("skill_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "application_id"],
            ["applications.user_id", "applications.id"],
            name="fk_application_skills_user_application",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "skill_id"],
            ["skills.user_id", "skills.id"],
            name="fk_application_skills_user_skill",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "application_id", "skill_id"),
    )
    op.create_table(
        "personal_notes",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("application_id", sa.BigInteger(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "application_id"],
            ["applications.user_id", "applications.id"],
            name="fk_personal_notes_user_application",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_personal_notes_user_application",
        "personal_notes",
        ["user_id", "application_id"],
    )
    op.execute(
        """
        CREATE VIEW upcoming_interview_reminders
        WITH (security_barrier = true)
        AS
        SELECT
            i.id AS interview_id,
            u.email AS recipient_email,
            i.scheduled_at,
            a.job_title,
            c.name AS company_name,
            i.interview_type,
            i.location,
            i.meeting_url
        FROM interviews AS i
        JOIN applications AS a
          ON a.id = i.application_id
         AND a.user_id = i.user_id
        JOIN companies AS c
          ON c.id = a.company_id
         AND c.user_id = a.user_id
        JOIN users AS u
          ON u.id = i.user_id
        WHERE i.status = 'scheduled'
          AND i.scheduled_at > CURRENT_TIMESTAMP
        """
    )


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS upcoming_interview_reminders")
    op.drop_index(
        "ix_personal_notes_user_application", table_name="personal_notes"
    )
    op.drop_table("personal_notes")
    op.drop_table("application_skills")
    op.drop_index("ix_deadlines_user_due_at", table_name="deadlines")
    op.drop_table("deadlines")
    op.drop_index(
        "ix_interviews_status_scheduled_at", table_name="interviews"
    )
    op.drop_table("interviews")
    op.drop_index(
        "ix_applications_status_code", table_name="applications"
    )
    op.drop_index(
        "ix_applications_user_company", table_name="applications"
    )
    op.drop_table("applications")
    op.drop_table("skills")
    op.drop_table("companies")
    op.drop_table("application_statuses")
    op.drop_table("users")
