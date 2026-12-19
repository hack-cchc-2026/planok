from src.modules.criteria.models.criteria_proposal_model import CriteriaProposal
from src.modules.project.models.work_item_model import WorkItem
from src.shared.schemas.criteria_proposal_schemas import CriteriaProposalSchema


def build_criteria_proposal_schema(proposal: CriteriaProposal, work_item: WorkItem) -> CriteriaProposalSchema:
    return CriteriaProposalSchema(
        id=proposal.id,
        work_item_id=proposal.work_item_id,
        work_item_name=work_item.name,
        edt_code=work_item.edt_code,
        level=proposal.level,
        sheet_id=proposal.sheet_id,
        text=proposal.text,
        discipline=proposal.discipline,
        source_kind=proposal.source_kind,
        source_ref=proposal.source_ref,
        method=proposal.method,
        status=proposal.status,
        created_at=proposal.created_at,
        created_by=proposal.created_by,
        reviewed_at=proposal.reviewed_at,
        reviewed_by=proposal.reviewed_by,
    )
