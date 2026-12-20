"""keep what the auditor declared when the reviewer changes the result

- evidences.declared_result: the result the auditor registered, only when whoever reviewed it confirmed the
  evidence with a different result. Null means the result was never changed in the review.

Revision ID: 016
Revises: 015
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "016"
down_revision: str | None = "015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("evidences", sa.Column("declared_result", sa.String(20), nullable=True))


def downgrade() -> None:
    op.drop_column("evidences", "declared_result")
