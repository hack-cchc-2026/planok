"""add multiple projects per tenant

- projects: status (borrador, activo, archivado), created_at y created_by; simulated_today pasa a
  cutoff_date y es opcional (sin fecha de corte, el proyecto usa la fecha de hoy en Chile).
- zones, work_items, evidences, evidence_photos y evidence_media llevan project_id. Las llaves pasan a
  (tenant_id, project_id, id) para que cada obra tenga sus propios P01 y E1.
- work_items: weight_pct (puntos enteros) pasa a weight_bp (centésimas de punto; suman 10.000).
- stored_files: project_id opcional (documentos de un proyecto).

Los datos existentes quedan en el proyecto que ya tenía cada organización, con estado activo.

Revision ID: 007
Revises: 006
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "007"
down_revision: str | None = "006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PROJECT_SCOPED_TABLES = ["zones", "work_items", "evidences", "evidence_photos", "evidence_media"]
FALLBACK_PROJECT_ID = "proyecto"
FALLBACK_PROJECT_NAME = "Proyecto"


def upgrade() -> None:
    # ---------- projects ----------
    op.add_column(
        "projects",
        sa.Column("status", sa.String(20), nullable=False, server_default="activo"),
    )
    op.alter_column("projects", "status", server_default=None)
    op.add_column(
        "projects",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.alter_column("projects", "created_at", server_default=None)
    op.add_column("projects", sa.Column("created_by", sa.String(36), nullable=True))
    op.alter_column("projects", "simulated_today", new_column_name="cutoff_date", nullable=True)
    op.create_index("ix_projects_tenant_status", "projects", ["tenant_id", "status"])

    # Una organización con datos pero sin proyecto (no debería existir) recibe uno para no perderlos.
    op.execute(
        f"""
        INSERT INTO projects (tenant_id, id, name, status, created_at, cutoff_date,
                              geofence_lat, geofence_lon, geofence_radius_m)
        SELECT DISTINCT z.tenant_id, '{FALLBACK_PROJECT_ID}', '{FALLBACK_PROJECT_NAME}', 'activo', now(), NULL::date,
               0, 0, 150
        FROM zones z
        WHERE NOT EXISTS (SELECT 1 FROM projects p WHERE p.tenant_id = z.tenant_id)
        """
    )

    # ---------- project_id en las tablas del dominio ----------
    for table in PROJECT_SCOPED_TABLES:
        op.add_column(table, sa.Column("project_id", sa.String(50), nullable=True))
        op.execute(
            f"""
            UPDATE {table} AS t
            SET project_id = (
                SELECT p.id FROM projects p
                WHERE p.tenant_id = t.tenant_id
                ORDER BY p.id
                LIMIT 1
            )
            """
        )
        op.alter_column(table, "project_id", nullable=False)

    op.drop_constraint("fk_evidence_media_evidence", "evidence_media", type_="foreignkey")
    op.drop_constraint("fk_evidence_photos_evidence", "evidence_photos", type_="foreignkey")
    op.drop_constraint("fk_evidences_work_item", "evidences", type_="foreignkey")
    op.drop_constraint("fk_work_items_zone", "work_items", type_="foreignkey")

    for table in ["zones", "work_items", "evidences"]:
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.create_primary_key(f"{table}_pkey", table, ["tenant_id", "project_id", "id"])

    op.create_foreign_key(
        "fk_zones_project",
        "zones",
        "projects",
        ["tenant_id", "project_id"],
        ["tenant_id", "id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_work_items_zone",
        "work_items",
        "zones",
        ["tenant_id", "project_id", "zone_id"],
        ["tenant_id", "project_id", "id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_evidences_work_item",
        "evidences",
        "work_items",
        ["tenant_id", "project_id", "work_item_id"],
        ["tenant_id", "project_id", "id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_evidence_photos_evidence",
        "evidence_photos",
        "evidences",
        ["tenant_id", "project_id", "evidence_id"],
        ["tenant_id", "project_id", "id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "ix_evidence_photos_tenant_project",
        "evidence_photos",
        ["tenant_id", "project_id"],
    )
    op.create_foreign_key(
        "fk_evidence_media_evidence",
        "evidence_media",
        "evidences",
        ["tenant_id", "project_id", "evidence_id"],
        ["tenant_id", "project_id", "id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "ix_evidence_media_tenant_project",
        "evidence_media",
        ["tenant_id", "project_id"],
    )

    # ---------- pesos en centésimas de punto ----------
    op.alter_column("work_items", "weight_pct", new_column_name="weight_bp")
    op.execute("UPDATE work_items SET weight_bp = weight_bp * 100")

    # ---------- documentos de un proyecto ----------
    op.add_column("stored_files", sa.Column("project_id", sa.String(50), nullable=True))
    op.create_index("ix_stored_files_tenant_project", "stored_files", ["tenant_id", "project_id"])
    # Si se borra el proyecto, el archivo queda en la organización sin proyecto (solo project_id a NULL).
    op.execute(
        """
        ALTER TABLE stored_files
        ADD CONSTRAINT fk_stored_files_project
        FOREIGN KEY (tenant_id, project_id) REFERENCES projects (tenant_id, id)
        ON DELETE SET NULL (project_id)
        """
    )


def downgrade() -> None:
    # Antes de 006 cada organización tenía un solo proyecto. Se conserva el primero activo por fecha
    # de creación (o el primero creado) y se borran los demás proyectos con sus datos.
    op.execute(
        """
        CREATE TEMP TABLE kept_projects ON COMMIT DROP AS
        SELECT DISTINCT ON (tenant_id) tenant_id, id
        FROM projects
        ORDER BY tenant_id, (status = 'activo') DESC, created_at, id
        """
    )

    op.drop_constraint("fk_stored_files_project", "stored_files", type_="foreignkey")
    op.drop_index("ix_stored_files_tenant_project", table_name="stored_files")
    op.drop_column("stored_files", "project_id")

    for table in ["evidence_media", "evidence_photos", "evidences", "work_items", "zones"]:
        op.execute(
            f"""
            DELETE FROM {table} AS t
            WHERE NOT EXISTS (
                SELECT 1 FROM kept_projects k
                WHERE k.tenant_id = t.tenant_id AND k.id = t.project_id
            )
            """
        )
    op.execute(
        """
        DELETE FROM projects AS p
        WHERE NOT EXISTS (
            SELECT 1 FROM kept_projects k WHERE k.tenant_id = p.tenant_id AND k.id = p.id
        )
        """
    )

    # Los pesos vuelven a puntos enteros (se redondean si tenían decimales).
    op.execute("UPDATE work_items SET weight_bp = ROUND(weight_bp / 100.0)")
    op.alter_column("work_items", "weight_bp", new_column_name="weight_pct")

    op.drop_index("ix_evidence_media_tenant_project", table_name="evidence_media")
    op.drop_constraint("fk_evidence_media_evidence", "evidence_media", type_="foreignkey")
    op.drop_index("ix_evidence_photos_tenant_project", table_name="evidence_photos")
    op.drop_constraint("fk_evidence_photos_evidence", "evidence_photos", type_="foreignkey")
    op.drop_constraint("fk_evidences_work_item", "evidences", type_="foreignkey")
    op.drop_constraint("fk_work_items_zone", "work_items", type_="foreignkey")
    op.drop_constraint("fk_zones_project", "zones", type_="foreignkey")

    for table in ["evidences", "work_items", "zones"]:
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.create_primary_key(f"{table}_pkey", table, ["tenant_id", "id"])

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
    op.create_foreign_key(
        "fk_evidence_media_evidence",
        "evidence_media",
        "evidences",
        ["tenant_id", "evidence_id"],
        ["tenant_id", "id"],
        ondelete="CASCADE",
    )

    for table in PROJECT_SCOPED_TABLES:
        op.drop_column(table, "project_id")

    # Sin fecha de corte, el proyecto vuelve con la fecha del día como fecha simulada.
    op.execute("UPDATE projects SET cutoff_date = CURRENT_DATE WHERE cutoff_date IS NULL")
    op.alter_column("projects", "cutoff_date", new_column_name="simulated_today", nullable=False)
    op.drop_index("ix_projects_tenant_status", table_name="projects")
    op.drop_column("projects", "created_by")
    op.drop_column("projects", "created_at")
    op.drop_column("projects", "status")
