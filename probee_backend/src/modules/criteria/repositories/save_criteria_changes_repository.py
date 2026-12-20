from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.criteria.models.criteria_proposal_model import CriteriaProposal
from src.modules.project.models.work_item_model import WorkItem


class SaveCriteriaChangesRepository:
    """Guarda propuestas y partidas cambiadas en una sola transacción."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, entities: list[CriteriaProposal | WorkItem]) -> None:
        self.session.add_all(entities)
        await self.session.commit()
