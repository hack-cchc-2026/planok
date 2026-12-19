"""plan sheets with the floors they cover, specialty layers and zones drawn on a sheet

- plan_sheets: a floor plan image (rendered from a PDF page, an image or a DXF) and the floors it covers
  (for example 2 to 14 for a typical floor). Zones proposed from a DXF wait in proposed_zones.
- sheet_layers: specialty drawings (electrical, plumbing, structure) laid over a sheet.
- zones: sheet_id, optional. The auditorium zones keep their own drawing and have no sheet.

Revision ID: 010
Revises: 009
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "010"
down_revision: str | None = "009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _key_columns() -> list[sa.Column]:
    return [
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("id", sa.String(50), primary_key=True),
    ]


def _image_columns() -> list[sa.Column]:
    return [
        sa.Column("image_file_id", sa.String(36), sa.ForeignKey("stored_files.id"), nullable=False),
        sa.Column("source_file_id", sa.String(36), sa.ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True),
        sa.Column("source_page", sa.Integer(), nullable=True),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "plan_sheets",
        *_key_columns(),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("code", sa.String(30), nullable=True),
        sa.Column("levels", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("proposed_zones", postgresql.JSONB(), nullable=False, server_default="[]"),
        # Encuadre del DXF [min_x, min_y, max_x, max_y]: las capas DXF se dibujan con él para calzar.
        sa.Column("frame", postgresql.JSONB(), nullable=True),
        *_image_columns(),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_plan_sheets_project",
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "sheet_layers",
        *_key_columns(),
        sa.Column("sheet_id", sa.String(50), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("discipline", sa.String(20), nullable=False),
        *_image_columns(),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id", "sheet_id"],
            ["plan_sheets.tenant_id", "plan_sheets.project_id", "plan_sheets.id"],
            name="fk_sheet_layers_sheet",
            ondelete="CASCADE",
        ),
    )
    op.add_column("zones", sa.Column("sheet_id", sa.String(50), nullable=True))
    op.create_foreign_key(
        "fk_zones_sheet",
        "zones",
        "plan_sheets",
        ["tenant_id", "project_id", "sheet_id"],
        ["tenant_id", "project_id", "id"],
    )


def downgrade() -> None:
    # Los recintos dibujados sobre una lámina no existían antes: se sueltan sus partidas y se borran.
    op.execute(
        "UPDATE work_items SET zone_id = NULL FROM zones "
        "WHERE zones.tenant_id = work_items.tenant_id AND zones.project_id = work_items.project_id "
        "AND zones.id = work_items.zone_id AND zones.sheet_id IS NOT NULL"
    )
    op.execute("DELETE FROM zones WHERE sheet_id IS NOT NULL")
    op.drop_constraint("fk_zones_sheet", "zones", type_="foreignkey")
    op.drop_column("zones", "sheet_id")
    op.drop_table("sheet_layers")
    op.drop_table("plan_sheets")
