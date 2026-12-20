"""review criteria proposed from the specialty drawings

- criteria_proposals: review criteria for existing work items, read from the specialty layers (electrical,
  plumbing, structure), the reference drawings (single-line diagram, section) and the technical notes of the
  project sheet. They are proposed by rules or by the model, and a person with plan:write accepts, edits or
  discards them. They never create work items nor change weights.
- work_items.criteria_sources: where each accepted criterion came from ({criterion text: "ELE-01 · EL-TABL"}).

Revision ID: 014
Revises: 013
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "014"
down_revision: str | None = "013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "work_items",
        sa.Column("criteria_sources", postgresql.JSONB(), nullable=False, server_default="{}"),
    )
    op.create_table(
        "criteria_proposals",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("work_item_id", sa.String(50), nullable=False),
        sa.Column("level", sa.Integer(), nullable=True),
        sa.Column("sheet_id", sa.String(50), nullable=True),
        sa.Column("text", sa.String(300), nullable=False),
        sa.Column("discipline", sa.String(20), nullable=False),
        sa.Column("source_kind", sa.String(20), nullable=False),
        sa.Column("source_ref", sa.String(120), nullable=False),
        sa.Column("method", sa.String(10), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(12), nullable=False, server_default="propuesto"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(80), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewed_by", sa.String(80), nullable=True),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id", "work_item_id"],
            ["work_items.tenant_id", "work_items.project_id", "work_items.id"],
            name="fk_criteria_proposals_work_item",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_criteria_proposals_status", "criteria_proposals", ["tenant_id", "project_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_criteria_proposals_status", table_name="criteria_proposals")
    op.drop_table("criteria_proposals")
    op.drop_column("work_items", "criteria_sources")
