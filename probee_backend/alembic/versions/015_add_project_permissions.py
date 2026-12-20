"""permissions per project and the company of each person

- tenant_users.company: the company a person works for (owner, builder, subcontractor, inspection). People from
  other companies are users of the organization that owns the project.
- project_permissions: permissions a person has in one project, on top of the organization ones (which keep
  applying to every project). Who granted them and when.
- The company of whoever registered or reviewed an evidence and prepared, submitted or reviewed a payment
  statement, as it was at that moment.

Revision ID: 015
Revises: 014
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "015"
down_revision: str | None = "014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

COMPANY_COLUMNS = {
    "evidences": ("auditor_company", "reviewed_by_company"),
    "payment_statements": ("prepared_by_company", "submitted_by_company", "reviewed_by_company"),
}


def upgrade() -> None:
    op.add_column("tenant_users", sa.Column("company", sa.String(120), nullable=True))
    op.create_table(
        "project_permissions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.String(36), nullable=False),
        sa.Column("project_id", sa.String(50), nullable=False),
        sa.Column("tenant_user_id", sa.String(36), sa.ForeignKey("tenant_users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("module", sa.String(30), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.Column("granted_by", sa.String(80), nullable=True),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_project_permissions_project",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "tenant_id", "project_id", "tenant_user_id", "module", "action", name="uq_project_permission"
        ),
    )
    op.create_index("ix_project_permissions_user", "project_permissions", ["tenant_user_id"])
    for table, columns in COMPANY_COLUMNS.items():
        for column in columns:
            op.add_column(table, sa.Column(column, sa.String(120), nullable=True))


def downgrade() -> None:
    for table, columns in COMPANY_COLUMNS.items():
        for column in columns:
            op.drop_column(table, column)
    op.drop_index("ix_project_permissions_user", table_name="project_permissions")
    op.drop_table("project_permissions")
    op.drop_column("tenant_users", "company")
