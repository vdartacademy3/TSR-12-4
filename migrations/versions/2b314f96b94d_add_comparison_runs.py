
"""Add comparison runs.

Revision ID: 2b314f96b94d
Revises: b92a41d70e1f
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "2b314f96b94d"
down_revision: Union[str, Sequence[str], None] = "b92a41d70e1f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Create comparison history table.
    op.create_table(
        "comparison_runs",

        sa.Column(
            "id",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "property_id",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "status",
            sa.String(length=50),
            nullable=False
        ),

        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=True
        ),

        sa.ForeignKeyConstraint(
            ["property_id"],
            ["property_records.id"],
            name="comparison_runs_property_id_fkey"
        ),

        sa.PrimaryKeyConstraint("id")
    )

    op.create_index(
        "ix_comparison_runs_id",
        "comparison_runs",
        ["id"],
        unique=False
    )

    # Add comparison run reference to existing comparison records.
    op.add_column(
        "comparison_records",
        sa.Column(
            "comparison_run_id",
            sa.Integer(),
            nullable=True
        )
    )

    op.create_foreign_key(
        "comparison_records_comparison_run_id_fkey",
        "comparison_records",
        "comparison_runs",
        ["comparison_run_id"],
        ["id"]
    )


def downgrade() -> None:

    op.drop_constraint(
        "comparison_records_comparison_run_id_fkey",
        "comparison_records",
        type_="foreignkey"
    )

    op.drop_column(
        "comparison_records",
        "comparison_run_id"
    )

    op.drop_index(
        "ix_comparison_runs_id",
        table_name="comparison_runs"
    )

    op.drop_table("comparison_runs")
