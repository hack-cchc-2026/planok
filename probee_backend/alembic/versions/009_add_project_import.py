"""import a project from its budget, schedule and data sheet

- projects: contract data (currency, UF value, retention, VAT, overhead, profit, owner, contractor and mode), optional.
- budget_chapters and budget_items: the budget read from the Excel, keyed by (tenant_id, project_id, id).
- work_items: EDT code, chapter, floor (level), planned start, declared progress, kind (pago or control) and
  source. The zone becomes optional: a project imported without a drawn plan has no zones yet.
- project_documents: links stored files with a project and a document type.
- stored_files.content_type grows to 100 characters (the Excel content type is longer than 60).

Revision ID: 009
Revises: 008
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "009"
down_revision: str | None = "008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PROJECT_CONTRACT_COLUMNS = [
    sa.Column("currency", sa.String(10), nullable=True),
    sa.Column("uf_value", sa.Float(), nullable=True),
    sa.Column("retention_pct", sa.Float(), nullable=True),
    sa.Column("vat_pct", sa.Float(), nullable=True),
    sa.Column("overhead_pct", sa.Float(), nullable=True),
    sa.Column("profit_pct", sa.Float(), nullable=True),
    sa.Column("owner_name", sa.String(200), nullable=True),
    sa.Column("contractor_name", sa.String(200), nullable=True),
    sa.Column("contract_mode", sa.String(100), nullable=True),
]

WORK_ITEM_COLUMNS = [
    sa.Column("edt_code", sa.String(30), nullable=True),
    sa.Column("chapter", sa.String(200), nullable=True),
    sa.Column("level", sa.Integer(), nullable=True),
    sa.Column("planned_start", sa.Date(), nullable=True),
    sa.Column("declared_pct", sa.Float(), nullable=True),
    sa.Column("kind", sa.String(10), nullable=False, server_default="pago"),
    sa.Column("source", sa.String(200), nullable=True),
]


def upgrade() -> None:
    for column in PROJECT_CONTRACT_COLUMNS:
        op.add_column("projects", column)

    for column in WORK_ITEM_COLUMNS:
        op.add_column("work_items", column)
    op.alter_column("work_items", "zone_id", existing_type=sa.String(50), nullable=True)

    op.alter_column("stored_files", "content_type", existing_type=sa.String(60), type_=sa.String(100))

    op.create_table(
        "budget_chapters",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("direct_cost", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_budget_chapters_project",
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "budget_items",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("chapter_id", sa.String(50), nullable=False),
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("unit", sa.String(20), nullable=True),
        sa.Column("quantity", sa.Float(), nullable=True),
        sa.Column("unit_price", sa.Float(), nullable=True),
        sa.Column("total", sa.Float(), nullable=False),
        sa.Column("source", sa.String(200), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id", "chapter_id"],
            ["budget_chapters.tenant_id", "budget_chapters.project_id", "budget_chapters.id"],
            name="fk_budget_items_chapter",
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "project_documents",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("file_id", sa.String(36), sa.ForeignKey("stored_files.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("doc_type", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(36), nullable=True),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_project_documents_project",
            ondelete="CASCADE",
        ),
    )


def downgrade() -> None:
    op.drop_table("project_documents")
    op.drop_table("budget_items")
    op.drop_table("budget_chapters")

    # Las planillas no cabían antes: se borran sus registros (los archivos quedan en el almacenamiento).
    op.execute("DELETE FROM stored_files WHERE kind = 'xlsx'")
    op.alter_column("stored_files", "content_type", existing_type=sa.String(100), type_=sa.String(60))

    # Las partidas importadas sin recinto no caben en el esquema anterior: se borran con sus evidencias.
    op.execute("DELETE FROM work_items WHERE zone_id IS NULL")
    op.alter_column("work_items", "zone_id", existing_type=sa.String(50), nullable=False)
    for column in reversed(WORK_ITEM_COLUMNS):
        op.drop_column("work_items", column.name)

    for column in reversed(PROJECT_CONTRACT_COLUMNS):
        op.drop_column("projects", column.name)
