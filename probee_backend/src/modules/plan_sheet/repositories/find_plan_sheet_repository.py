from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.plan_sheet_model import PlanSheet


class FindPlanSheetRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, sheet_id: str) -> PlanSheet | None:
        result = await self.session.execute(
            select(PlanSheet).where(
                PlanSheet.tenant_id == tenant_id, PlanSheet.project_id == project_id, PlanSheet.id == sheet_id
            )
        )
        return result.scalar_one_or_none()
