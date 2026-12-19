"""create projects, zones, work items, evidences and evidence photos

Revision ID: 001
Revises:
Create Date: 2026-12-18
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("simulated_today", sa.Date(), nullable=False),
        sa.Column("geofence_lat", sa.Float(), nullable=False),
        sa.Column("geofence_lon", sa.Float(), nullable=False),
        sa.Column("geofence_radius_m", sa.Float(), nullable=False),
    )

    op.create_table(
        "zones",
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("floor_plan", postgresql.JSONB(), nullable=False),
    )

    op.create_table(
        "work_items",
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("zone_id", sa.String(50), sa.ForeignKey("zones.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("weight_pct", sa.Integer(), nullable=False),
        sa.Column("planned_date", sa.Date(), nullable=False),
        sa.Column("criteria", postgresql.JSONB(), nullable=False),
    )
    op.create_index("ix_work_items_zone_id", "work_items", ["zone_id"])

    op.create_table(
        "evidences",
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("work_item_id", sa.String(50), sa.ForeignKey("work_items.id"), nullable=False),
        sa.Column("auditor", sa.String(40), nullable=False),
        sa.Column("result", sa.String(20), nullable=False),
        sa.Column("criteria_met", postgresql.JSONB(), nullable=False),
        sa.Column("comment", sa.String(200), nullable=False),
        sa.Column("flags", postgresql.JSONB(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("registered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_by", sa.String(40), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
    )
    op.create_index("ix_evidences_work_item_id", "evidences", ["work_item_id"])
    op.create_index("ix_evidences_status", "evidences", ["status"])

    op.create_table(
        "evidence_photos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "evidence_id",
            sa.String(50),
            sa.ForeignKey("evidences.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(500), nullable=False),
        sa.Column("hash", sa.String(64), nullable=False),
        sa.Column("perceptual_hash", sa.String(16), nullable=True),
        sa.Column("lat", sa.Float(), nullable=True),
        sa.Column("lon", sa.Float(), nullable=True),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_evidence_photos_evidence_id", "evidence_photos", ["evidence_id"])
    op.create_index("ix_evidence_photos_hash", "evidence_photos", ["hash"])


def downgrade() -> None:
    op.drop_table("evidence_photos")
    op.drop_table("evidences")
    op.drop_table("work_items")
    op.drop_table("zones")
    op.drop_table("projects")
