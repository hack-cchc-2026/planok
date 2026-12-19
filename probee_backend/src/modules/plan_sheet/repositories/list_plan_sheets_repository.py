from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.plan_sheet_model import PlanSheet


class ListPlanSheetsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[PlanSheet]:
        result = await self.session.execute(
            select(PlanSheet)
            .where(PlanSheet.tenant_id == tenant_id, PlanSheet.project_id == project_id)
            .order_by(PlanSheet.position, PlanSheet.created_at)
        )
        return list(result.scalars().all())
