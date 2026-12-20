from src.shared.helpers.imports.hide_proposal_costs_helper import hide_proposal_costs
from src.shared.schemas.import_proposal_schemas import (
    ImportProposalSchema,
    ProposalBudgetSchema,
    ProposalChapterSchema,
    ProposalProjectSchema,
    ProposalWarningSchema,
)


def test_hides_amounts_but_keeps_chapters_and_item_codes():
    proposal = ImportProposalSchema(
        project=ProposalProjectSchema(name="Mirador", contract_amount=2400, uf_value=41000, vat_pct=19),
        sources={},
        budget=ProposalBudgetSchema(
            sheet_name="Presupuesto",
            direct_cost=2000,
            item_count=9,
            chapters=[ProposalChapterSchema(code="1", name="OBRAS", direct_cost=300, payment_item_count=2, source="A5")],
        ),
        work_items=[],
        warnings=[
            ProposalWarningSchema(origin="presupuesto", message="Ítem 2.1.1 (fila 9): cantidad × P.U. da 1.600,00, pero el total dice 650,00.")
        ],
        documents=[],
        weight_sum_bp=10_000,
        payment_item_count=7,
        control_item_count=2,
    )

    hidden = hide_proposal_costs(proposal)

    assert (hidden.budget.direct_cost, hidden.budget.chapters[0].direct_cost) == (None, None)
    assert hidden.budget.chapters[0].name == "OBRAS"
    assert (hidden.project.contract_amount, hidden.project.uf_value, hidden.project.vat_pct) == (None, None, 19)
    assert hidden.warnings[0].message == (
        "Ítem 2.1.1 (fila 9): cantidad × P.U. da (monto oculto), pero el total dice (monto oculto)."
    )
