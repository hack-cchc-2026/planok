"""add per-tenant llm provider settings

Revision ID: 004
Revises: 003
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "004"
down_revision: str | None = "003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

COLUMNS = [
    ("llm_provider", sa.String(20), "platform"),
    ("llm_model", sa.String(120), ""),
    ("llm_region", sa.String(30), ""),
    ("llm_base_url", sa.String(300), ""),
    ("llm_api_key_encrypted", sa.Text(), ""),
    ("llm_api_key_hint", sa.String(8), ""),
]


def upgrade() -> None:
    for name, column_type, default in COLUMNS:
        op.add_column("tenants", sa.Column(name, column_type, nullable=False, server_default=default))


def downgrade() -> None:
    for name, _, _ in reversed(COLUMNS):
        op.drop_column("tenants", name)
