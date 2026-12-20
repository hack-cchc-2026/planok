"""where the geofence of a project comes from: its address (geocoded) or set by hand

- projects.geofence_source: "address" when the center was located from the address, "manual" when it was set
  by hand. Null means the project is not located yet (its geofence center is 0, 0).
- projects.geofence_label: the place the address was matched to, to show it to the person.

Revision ID: 017
Revises: 016
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "017"
down_revision: str | None = "016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("projects", sa.Column("geofence_source", sa.String(20), nullable=True))
    op.add_column("projects", sa.Column("geofence_label", sa.String(300), nullable=True))
    # Los proyectos que ya tienen un centro distinto de (0, 0) lo recibieron a mano o desde la semilla.
    op.execute("UPDATE projects SET geofence_source = 'manual' WHERE NOT (geofence_lat = 0 AND geofence_lon = 0)")


def downgrade() -> None:
    op.drop_column("projects", "geofence_label")
    op.drop_column("projects", "geofence_source")
