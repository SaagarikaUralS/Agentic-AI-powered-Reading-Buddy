"""Add stable passage identifiers and source locations

Revision ID: afbfd2562075
Revises: bcfde2aabc99
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'afbfd2562075'
down_revision: Union[str, Sequence[str], None] = 'bcfde2aabc99'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    # Add source_ref only if it doesn't already exist.
    chapter_columns = {
        column["name"]
        for column in inspector.get_columns("chapters")
    }

    if "source_ref" not in chapter_columns:
        op.add_column(
            "chapters",
            sa.Column("source_ref", sa.String(1000), nullable=True)
        )

    # Add stable_id only if it doesn't already exist.
    passage_columns = {
        column["name"]
        for column in inspector.get_columns("passages")
    }

    if "stable_id" not in passage_columns:
        op.add_column(
            "passages",
            sa.Column("stable_id", sa.String(64), nullable=True)
        )

    if "location_data" not in passage_columns:
        op.add_column(
            "passages",
            sa.Column("location_data", sa.JSON(), nullable=True)
        )

    # SQLite does not enforce VARCHAR length limits,
    # so we don't need to rebuild the table to change
    # epub_location from VARCHAR(500) to VARCHAR(1000).

    # Create a unique index for stable_id if missing.
    inspector = sa.inspect(connection)

    existing_indexes = {
        index["name"]
        for index in inspector.get_indexes("passages")
    }

    if "ix_passages_stable_id" not in existing_indexes:
        op.create_index(
            "ix_passages_stable_id",
            "passages",
            ["stable_id"],
            unique=True
        )


def downgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    existing_indexes = {
        index["name"]
        for index in inspector.get_indexes("passages")
    }

    if "ix_passages_stable_id" in existing_indexes:
        op.drop_index(
            "ix_passages_stable_id",
            table_name="passages"
        )

    passage_columns = {
        column["name"]
        for column in inspector.get_columns("passages")
    }

    if "location_data" in passage_columns:
        op.drop_column("passages", "location_data")

    if "stable_id" in passage_columns:
        op.drop_column("passages", "stable_id")

    chapter_columns = {
        column["name"]
        for column in inspector.get_columns("chapters")
    }

    if "source_ref" in chapter_columns:
        op.drop_column("chapters", "source_ref")