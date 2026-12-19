from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto
from src.modules.project.models.project_model import Project
from src.modules.project.models.work_item_model import WorkItem
from src.modules.project.models.zone_model import Zone
from src.shared.schemas.seed_data_schema import SeedDataSchema


class ReplaceSeedDataRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, seed: SeedDataSchema) -> None:
        for model in (EvidencePhoto, Evidence, WorkItem, Zone, Project):
            await self.session.execute(delete(model).where(model.tenant_id == tenant_id))

        self.session.add(
            Project(
                tenant_id=tenant_id,
                id=seed.project.id,
                name=seed.project.name,
                simulated_today=seed.project.simulated_today,
                geofence_lat=seed.project.geofence.lat,
                geofence_lon=seed.project.geofence.lon,
                geofence_radius_m=seed.project.geofence.radius_m,
            )
        )
        self.session.add_all(
            Zone(
                tenant_id=tenant_id,
                id=zone.id,
                name=zone.name,
                floor_plan=zone.floor_plan.model_dump(),
            )
            for zone in seed.zones
        )
        await self.session.flush()

        self.session.add_all(
            WorkItem(tenant_id=tenant_id, **work_item.model_dump())
            for work_item in seed.work_items
        )
        await self.session.flush()

        for evidence in seed.evidences:
            self.session.add(
                Evidence(
                    tenant_id=tenant_id,
                    id=evidence.id,
                    work_item_id=evidence.work_item_id,
                    auditor=evidence.auditor,
                    result=evidence.result.value,
                    criteria_met=evidence.criteria_met,
                    comment=evidence.comment,
                    flags=[flag.value for flag in evidence.flags],
                    status=evidence.status.value,
                    registered_at=evidence.registered_at,
                    reviewed_by=evidence.reviewed_by,
                    reviewed_at=evidence.reviewed_at,
                    rejection_reason=evidence.rejection_reason,
                    photos=[
                        EvidencePhoto(tenant_id=tenant_id, position=position, **photo.model_dump())
                        for position, photo in enumerate(evidence.photos)
                    ],
                )
            )

        await self.session.commit()
