"""Add LinkedIn and GitHub links to company and faculty profiles.

Revision ID: ab12cd34ef56
Revises: 399e33e976ee
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "ab12cd34ef56"
down_revision = "399e33e976ee"
branch_labels = None
depends_on = None


def _add_if_missing(table_name: str, column: sa.Column) -> None:
    bind = op.get_bind()
    columns = {c["name"] for c in inspect(bind).get_columns(table_name)}
    if column.name not in columns:
        op.add_column(table_name, column)


def upgrade() -> None:
    _add_if_missing("company_profiles", sa.Column("linkedin_url", sa.String(length=255), nullable=True))
    _add_if_missing("company_profiles", sa.Column("github_url", sa.String(length=255), nullable=True))
    _add_if_missing("faculty_profiles", sa.Column("linkedin_url", sa.String(length=255), nullable=True))
    _add_if_missing("faculty_profiles", sa.Column("github_url", sa.String(length=255), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    for table, column in [("faculty_profiles", "github_url"), ("faculty_profiles", "linkedin_url"), ("company_profiles", "github_url"), ("company_profiles", "linkedin_url")]:
        columns = {c["name"] for c in inspect(bind).get_columns(table)}
        if column in columns:
            op.drop_column(table, column)
