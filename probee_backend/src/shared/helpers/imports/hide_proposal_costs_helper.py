from src.shared.schemas.import_proposal_schemas import ImportProposalSchema


def hide_proposal_costs(proposal: ImportProposalSchema) -> ImportProposalSchema:
    """Quita los montos de la propuesta para quien no ve el presupuesto (sin budget:read).
    Los pesos, capítulos y fechas se mantienen: con ellos se arma el plan."""
    budget = proposal.budget
    if budget is not None:
        budget = budget.model_copy(
            update={
                "direct_cost": None,
                "chapters": [chapter.model_copy(update={"direct_cost": None}) for chapter in budget.chapters],
            }
        )
    return proposal.model_copy(
        update={"budget": budget, "project": proposal.project.model_copy(update={"contract_amount": None})}
    )
