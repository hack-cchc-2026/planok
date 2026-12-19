"""add gps position and capture time to evidence media

Revision ID: 006
Revises: 005
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "006"
down_revision: str | None = "005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("evidence_media", sa.Column("lat", sa.Float(), nullable=True))
    op.add_column("evidence_media", sa.Column("lon", sa.Float(), nullable=True))
    op.add_column("evidence_media", sa.Column("captured_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("evidence_media", "captured_at")
    op.drop_column("evidence_media", "lon")
    op.drop_column("evidence_media", "lat")
