"""payment statements from the declared and the verified progress, the payment mode and the budget module

- projects: payment_mode, "hito" (an activity is paid in full once its evidence is verified) or "parcial"
  (the auditor records a percentage on the evidence and the last verified one is paid).
- evidences: progress_pct (0 to 100), the percentage of the activity seen done, used in partial payment projects.
- payment_statements and payment_statement_lines: a payment statement per cutoff date, with its contract
  figures, its totals in UF and in pesos and one line per paid activity (contracted, declared, verified,
  accumulated, previous and period amounts, and the approved evidences behind it). Amounts are NUMERIC.
- budget module ("Presupuesto y pagos"): enabled for every tenant. In the demo tenant the administrator
  gets read, write and approve, and the owner (mandante) gets read and approve.

Revision ID: 011
Revises: 010
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "011"
down_revision: str | None = "010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Montos en UF (o en la moneda del contrato) con 2 decimales y porcentajes de 0 a 100.
AMOUNT = sa.Numeric(16, 2)
PCT = sa.Numeric(6, 3)
TOTAL_COLUMNS = (
    "contracted_direct_cost",
    "declared_direct_cost",
    "verified_direct_cost",
    "pending_direct_cost",
    "previous_direct_cost",
    "period_direct_cost",
    "overhead",
    "profit",
    "net",
    "retention",
    "vat",
    "total_to_pay",
)
# Los mismos totales del período en pesos (enteros), con el valor UF usado.
CLP_TOTAL_COLUMNS = ("period_direct_cost", "overhead", "profit", "net", "retention", "vat", "total_to_pay")
DEMO_TENANT_ID = "00000000-0000-0000-0000-000000000001"
DEMO_BUDGET_PERMISSIONS = {
    "admin@demo.probee.cl": ("read", "write", "approve"),
    "mandante@demo.probee.cl": ("read", "approve"),
}


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column("payment_mode", sa.String(10), nullable=False, server_default="hito"),
    )
    op.add_column("evidences", sa.Column("progress_pct", sa.Numeric(5, 2), nullable=True))

    op.create_table(
        "payment_statements",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("cutoff_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("payment_mode", sa.String(10), nullable=False),
        sa.Column("currency", sa.String(10), nullable=True),
        sa.Column("uf_value", sa.Numeric(14, 2), nullable=True),
        sa.Column("overhead_pct", PCT, nullable=False, server_default="0"),
        sa.Column("profit_pct", PCT, nullable=False, server_default="0"),
        sa.Column("retention_pct", PCT, nullable=False, server_default="0"),
        sa.Column("vat_pct", PCT, nullable=False, server_default="0"),
        *[sa.Column(name, AMOUNT, nullable=False) for name in TOTAL_COLUMNS],
        *[sa.Column(f"{name}_clp", sa.BigInteger(), nullable=True) for name in CLP_TOTAL_COLUMNS],
        sa.Column("warnings", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("review_comment", sa.Text(), nullable=True),
        sa.Column("prepared_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("prepared_by", sa.String(80), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("submitted_by", sa.String(80), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewed_by", sa.String(80), nullable=True),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_payment_statements_project",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("tenant_id", "project_id", "number", name="uq_payment_statements_number"),
    )
    op.create_table(
        "payment_statement_lines",
        sa.Column("tenant_id", sa.String(36), sa.ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.String(50), primary_key=True),
        sa.Column("statement_id", sa.String(50), primary_key=True),
        sa.Column("work_item_id", sa.String(50), primary_key=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("edt_code", sa.String(30), nullable=True),
        sa.Column("chapter", sa.String(200), nullable=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("level", sa.Integer(), nullable=True),
        sa.Column("weight_bp", sa.Integer(), nullable=False),
        sa.Column("contracted_amount", AMOUNT, nullable=False),
        sa.Column("declared_pct", PCT, nullable=True),
        sa.Column("verified_pct", PCT, nullable=False),
        sa.Column("accumulated_amount", AMOUNT, nullable=False),
        sa.Column("previous_amount", AMOUNT, nullable=False),
        sa.Column("period_amount", AMOUNT, nullable=False),
        sa.Column("evidence_ids", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.ForeignKeyConstraint(
            ["tenant_id", "project_id", "statement_id"],
            ["payment_statements.tenant_id", "payment_statements.project_id", "payment_statements.id"],
            name="fk_payment_statement_lines_statement",
            ondelete="CASCADE",
        ),
    )

    op.execute(
        "UPDATE tenants SET enabled_modules = enabled_modules || '[\"budget\"]'::jsonb "
        "WHERE NOT enabled_modules ? 'budget'"
    )
    for email, actions in DEMO_BUDGET_PERMISSIONS.items():
        for action in actions:
            op.execute(
                sa.text(
                    "INSERT INTO tenant_user_permissions (tenant_user_id, module, action) "
                    "SELECT id, 'budget', :action FROM tenant_users "
                    "WHERE tenant_id = :tenant_id AND email = :email "
                    "ON CONFLICT ON CONSTRAINT uq_tenant_user_permission DO NOTHING"
                ).bindparams(action=action, tenant_id=DEMO_TENANT_ID, email=email)
            )


def downgrade() -> None:
    op.execute("DELETE FROM tenant_user_permissions WHERE module = 'budget'")
    op.execute("UPDATE tenants SET enabled_modules = enabled_modules - 'budget'")
    op.drop_table("payment_statement_lines")
    op.drop_table("payment_statements")
    op.drop_column("evidences", "progress_pct")
    op.drop_column("projects", "payment_mode")
