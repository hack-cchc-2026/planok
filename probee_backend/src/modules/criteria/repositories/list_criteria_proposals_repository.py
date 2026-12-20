from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.criteria.models.criteria_proposal_model import CriteriaProposal
from src.modules.project.models.work_item_model import WorkItem


class ListCriteriaProposalsRepository:
    """Propuestas del proyecto con su partida, por piso y partida. Los filtros vacíos no filtran."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        level: int | None = None,
        discipline: str | None = None,
        status: str | None = None,
        ids: list[str] | None = None,
    ) -> list[tuple[CriteriaProposal, WorkItem]]:
        query = (
            select(CriteriaProposal, WorkItem)
            .join(
                WorkItem,
                (WorkItem.tenant_id == CriteriaProposal.tenant_id)
                & (WorkItem.project_id == CriteriaProposal.project_id)
                & (WorkItem.id == CriteriaProposal.work_item_id),
            )
            .where(CriteriaProposal.tenant_id == tenant_id, CriteriaProposal.project_id == project_id)
        )
        if level is not None:
            query = query.where(CriteriaProposal.level == level)
        if discipline is not None:
            query = query.where(CriteriaProposal.discipline == discipline)
        if status is not None:
            query = query.where(CriteriaProposal.status == status)
        if ids is not None:
            query = query.where(CriteriaProposal.id.in_(ids))
        query = query.order_by(
            CriteriaProposal.level.nulls_last(), WorkItem.edt_code, CriteriaProposal.created_at, CriteriaProposal.position
        )
        result = await self.session.execute(query)
        return [(proposal, work_item) for proposal, work_item in result.all()]
