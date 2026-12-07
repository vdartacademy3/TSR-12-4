
"""Initial TSR database schema."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b92a41d70e1f"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agencies",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("agency_name", sa.String(255), nullable=False),
        sa.Column("report_format", sa.String(50)),
        sa.Column("created_at", sa.DateTime()),
        sa.UniqueConstraint(
            "agency_name",
            name="agencies_agency_name_key",
        ),
    )

    op.create_table(
        "property_records",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("property_reference", sa.String(100)),
        sa.Column("source_filename", sa.String(255)),
        sa.Column("ocr_data", sa.JSON(), nullable=False),
        sa.Column("government_data", sa.JSON()),
        sa.Column("created_at", sa.DateTime()),
    )

    op.create_table(
        "comparison_records",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("property_id", sa.Integer()),
        sa.Column("field_name", sa.String(255), nullable=False),
        sa.Column("ocr_value", sa.Text()),
        sa.Column("government_value", sa.Text()),
        sa.Column("match_status", sa.String(100), nullable=False),
        sa.Column("similarity_score", sa.String(20)),
        sa.Column("explanation", sa.Text()),
        sa.Column("created_at", sa.DateTime()),
        sa.ForeignKeyConstraint(
            ["property_id"],
            ["property_records.id"],
            name="comparison_records_property_id_fkey",
        ),
    )

    op.create_index("ix_agencies_id", "agencies", ["id"])
    op.create_index("ix_property_records_id", "property_records", ["id"])
    op.create_index(
        "ix_property_records_property_reference",
        "property_records",
        ["property_reference"],
    )
    op.create_index("ix_comparison_records_id", "comparison_records", ["id"])


def downgrade() -> None:
    op.drop_table("comparison_records")
    op.drop_table("agencies")
    op.drop_table("property_records")
