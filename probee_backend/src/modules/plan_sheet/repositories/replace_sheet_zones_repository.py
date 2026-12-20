from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.plan_sheet_model import PlanSheet
from src.modules.project.models.zone_model import Zone


class ReplaceSheetZonesRepository:
    """Deja en la lámina exactamente los recintos dados. Los propuestos se descartan solo si queda algún recinto."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, sheet: PlanSheet, removed_ids: list[str], zones: list[Zone]) -> None:
        if removed_ids:
            await self.session.execute(
                delete(Zone).where(
                    Zone.tenant_id == sheet.tenant_id,
                    Zone.project_id == sheet.project_id,
                    Zone.id.in_(removed_ids),
                )
            )
        for zone in zones:
            await self.session.merge(zone)
        if zones:
            sheet.proposed_zones = []
            self.session.add(sheet)

        await self.session.commit()
