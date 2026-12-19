"""add tenants, platform admins, tenant users with module permissions and tenant scoping

Los datos que existían pasan a la organización de demostración (slug "demo").

Revision ID: 002
Revises: 001
Create Date: 2026-12-19
"""

from collections.abc import Sequence
from datetime import datetime, timezone

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "002"
down_revision: str | None = "001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DEMO_TENANT_ID = "00000000-0000-0000-0000-000000000001"
ALL_MODULES = ["plan", "evidence", "review", "dashboard", "report", "users", "assistant", "mcp"]
SCOPED_TABLES = ["projects", "zones", "work_items", "evidences", "evidence_photos"]


def upgrade() -> None:
    tenants = op.create_table(
        "tenants",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("slug", sa.String(40), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("enabled_modules", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.bulk_insert(
        tenants,
        [
            {
                "id": DEMO_TENANT_ID,
                "slug": "demo",
                "name": "Auditorio de demostración",
                "is_active": True,
                "enabled_modules": ALL_MODULES,
                "created_at": datetime.now(timezone.utc),
            }
        ],
    )

    op.create_table(
        "platform_admins",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(254), nullable=False, unique=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("password_hash", sa.String(100), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "tenant_users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.String(36),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("password_hash", sa.String(100), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("tenant_id", "email", name="uq_tenant_users_tenant_email"),
    )
    op.create_index("ix_tenant_users_tenant_id", "tenant_users", ["tenant_id"])

    op.create_table(
        "tenant_user_permissions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "tenant_user_id",
            sa.String(36),
            sa.ForeignKey("tenant_users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("module", sa.String(30), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.UniqueConstraint("tenant_user_id", "module", "action", name="uq_tenant_user_permission"),
    )
    op.create_index(
        "ix_tenant_user_permissions_tenant_user_id",
        "tenant_user_permissions",
        ["tenant_user_id"],
    )

    # Cada tabla del dominio pasa a pertenecer a una organización.
    for table in SCOPED_TABLES:
        op.add_column(
            table,
            sa.Column("tenant_id", sa.String(36), nullable=False, server_default=DEMO_TENANT_ID),
        )
        op.alter_column(table, "tenant_id", server_default=None)

    # Las llaves pasan a ser (tenant_id, id) para que cada organización tenga sus propios P01, E1...
    op.drop_constraint("evidence_photos_evidence_id_fkey", "evidence_photos", type_="foreignkey")
    op.drop_constraint("evidences_work_item_id_fkey", "evidences", type_="foreignkey")
    op.drop_constraint("work_items_zone_id_fkey", "work_items", type_="foreignkey")
    for table in ["projects", "zones", "work_items", "evidences"]:
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.create_primary_key(f"{table}_pkey", table, ["tenant_id", "id"])
        op.create_foreign_key(
            f"fk_{table}_tenant",
            table,
            "tenants",
            ["tenant_id"],
            ["id"],
            ondelete="CASCADE",
        )

    op.create_foreign_key(
        "fk_work_items_zone",
        "work_items",
        "zones",
        ["tenant_id", "zone_id"],
        ["tenant_id", "id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_evidences_work_item",
        "evidences",
        "work_items",
        ["tenant_id", "work_item_id"],
        ["tenant_id", "id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_evidence_photos_evidence",
        "evidence_photos",
        "evidences",
        ["tenant_id", "evidence_id"],
        ["tenant_id", "id"],
        ondelete="CASCADE",
    )
    op.create_index("ix_evidence_photos_tenant_id", "evidence_photos", ["tenant_id"])

    # Los nombres de usuario ahora vienen de la cuenta (hasta 80 caracteres).
    op.alter_column("evidences", "auditor", type_=sa.String(80))
    op.alter_column("evidences", "reviewed_by", type_=sa.String(80))


def downgrade() -> None:
    op.execute(f"DELETE FROM evidence_photos WHERE tenant_id <> '{DEMO_TENANT_ID}'")
    op.execute(f"DELETE FROM evidences WHERE tenant_id <> '{DEMO_TENANT_ID}'")
    op.execute(f"DELETE FROM work_items WHERE tenant_id <> '{DEMO_TENANT_ID}'")
    op.execute(f"DELETE FROM zones WHERE tenant_id <> '{DEMO_TENANT_ID}'")
    op.execute(f"DELETE FROM projects WHERE tenant_id <> '{DEMO_TENANT_ID}'")

    op.alter_column("evidences", "reviewed_by", type_=sa.String(40))
    op.alter_column("evidences", "auditor", type_=sa.String(40))

    op.drop_index("ix_evidence_photos_tenant_id", table_name="evidence_photos")
    op.drop_constraint("fk_evidence_photos_evidence", "evidence_photos", type_="foreignkey")
    op.drop_constraint("fk_evidences_work_item", "evidences", type_="foreignkey")
    op.drop_constraint("fk_work_items_zone", "work_items", type_="foreignkey")
    for table in ["evidences", "work_items", "zones", "projects"]:
        op.drop_constraint(f"fk_{table}_tenant", table, type_="foreignkey")
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.create_primary_key(f"{table}_pkey", table, ["id"])

    op.create_foreign_key(
        "work_items_zone_id_fkey", "work_items", "zones", ["zone_id"], ["id"]
    )
    op.create_foreign_key(
        "evidences_work_item_id_fkey", "evidences", "work_items", ["work_item_id"], ["id"]
    )
    op.create_foreign_key(
        "evidence_photos_evidence_id_fkey",
        "evidence_photos",
        "evidences",
        ["evidence_id"],
        ["id"],
        ondelete="CASCADE",
    )
    for table in SCOPED_TABLES:
        op.drop_column(table, "tenant_id")

    op.drop_table("tenant_user_permissions")
    op.drop_table("tenant_users")
    op.drop_table("platform_admins")
    op.drop_table("tenants")
