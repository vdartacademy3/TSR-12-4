
"""Add verification records.

Revision ID: c4e8a91f62d3
Revises: 2b314f96b94d
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4e8a91f62d3"
down_revision: Union[str, Sequence[str], None] = "2b314f96b94d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "verification_records",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("comparison_record_id", sa.Integer(), nullable=False),
        sa.Column("verification_status", sa.String(length=30), nullable=False),
        sa.Column("reviewer_name", sa.String(length=255), nullable=False),
        sa.Column("decision", sa.Text(), nullable=True),
        sa.Column("comments", sa.Text(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["comparison_record_id"],
            ["comparison_records.id"],
            name="verification_records_comparison_record_id_fkey",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_verification_records_id",
        "verification_records",
        ["id"],
        unique=False,
    )

    op.create_index(
        "ix_verification_records_comparison_record_id",
        "verification_records",
        ["comparison_record_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_verification_records_comparison_record_id",
        table_name="verification_records",
    )
    op.drop_index(
        "ix_verification_records_id",
        table_name="verification_records",
    )
    op.drop_table("verification_records")
