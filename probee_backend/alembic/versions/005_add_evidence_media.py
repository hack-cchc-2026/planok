"""add video and audio attachments to evidences

Revision ID: 005
Revises: 004
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "005"
down_revision: str | None = "004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "evidence_media",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.String(36), nullable=False),
        sa.Column("evidence_id", sa.String(50), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(500), nullable=False),
        sa.Column("media_type", sa.String(10), nullable=False),
        sa.Column("kind", sa.String(10), nullable=False),
        sa.Column("filename", sa.String(120), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("added_by", sa.String(80), nullable=False),
        sa.Column("added_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "evidence_id"],
            ["evidences.tenant_id", "evidences.id"],
            name="fk_evidence_media_evidence",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_evidence_media_tenant_id", "evidence_media", ["tenant_id"])
    op.create_index("ix_evidence_media_evidence_id", "evidence_media", ["evidence_id"])
    op.create_index("ix_evidence_media_sha256", "evidence_media", ["sha256"])


def downgrade() -> None:
    op.drop_table("evidence_media")
