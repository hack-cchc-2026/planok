import re

from src.shared.schemas.import_proposal_schemas import ImportProposalSchema

# Los avisos del presupuesto escriben montos con dos decimales ("1.234,50"); los códigos EDT no tienen coma.
AMOUNT_PATTERN = re.compile(r"-?\d{1,3}(?:\.\d{3})*,\d{2}")
HIDDEN_AMOUNT = "(monto oculto)"


def hide_proposal_costs(proposal: ImportProposalSchema) -> ImportProposalSchema:
    """Quita los montos de la propuesta para quien no ve el presupuesto (sin budget:read).
    Los pesos, capítulos, porcentajes y fechas se mantienen: con ellos se arma el plan. El valor de la UF
    tampoco se envía; al aplicar se toma del presupuesto."""
    budget = proposal.budget
    if budget is not None:
        budget = budget.model_copy(
            update={
                "direct_cost": None,
                "chapters": [chapter.model_copy(update={"direct_cost": None}) for chapter in budget.chapters],
            }
        )
    warnings = [
        warning.model_copy(update={"message": AMOUNT_PATTERN.sub(HIDDEN_AMOUNT, warning.message)})
        for warning in proposal.warnings
    ]
    return proposal.model_copy(
        update={
            "budget": budget,
            "warnings": warnings,
            "project": proposal.project.model_copy(update={"contract_amount": None, "uf_value": None}),
        }
    )
