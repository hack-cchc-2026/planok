from datetime import datetime

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto
from src.modules.project.models.project_model import Project
from src.modules.project.models.work_item_model import WorkItem
from src.modules.project.models.zone_model import Zone
from src.shared.schemas.seed_data_schema import SeedDataSchema


class ReplaceSeedDataRepository:
    """Reemplaza solo el proyecto de la semilla dentro de la organización; los demás proyectos no se tocan."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, seed: SeedDataSchema, now: datetime) -> None:
        project_id = seed.project.id

        for model in (EvidencePhoto, Evidence, WorkItem, Zone):
            await self.session.execute(
                delete(model).where(model.tenant_id == tenant_id, model.project_id == project_id)
            )

        # El proyecto se actualiza en vez de borrarse: conserva su fecha de creación (y con ella su
        # lugar como primer proyecto activo) y los documentos que apuntan a él.
        project = await self.session.get(Project, (tenant_id, project_id))
        if project is None:
            project = Project(tenant_id=tenant_id, id=project_id, created_at=now, created_by=None)
            self.session.add(project)

        project.name = seed.project.name
        project.status = seed.project.status.value
        project.cutoff_date = seed.project.cutoff_date
        project.geofence_lat = seed.project.geofence.lat
        project.geofence_lon = seed.project.geofence.lon
        project.geofence_radius_m = seed.project.geofence.radius_m
        await self.session.flush()

        self.session.add_all(
            Zone(
                tenant_id=tenant_id,
                project_id=project_id,
                id=zone.id,
                name=zone.name,
                floor_plan=zone.floor_plan.model_dump(),
            )
            for zone in seed.zones
        )
        await self.session.flush()

        self.session.add_all(
            WorkItem(tenant_id=tenant_id, project_id=project_id, **work_item.model_dump())
            for work_item in seed.work_items
        )
        await self.session.flush()

        for evidence in seed.evidences:
            self.session.add(
                Evidence(
                    tenant_id=tenant_id,
                    project_id=project_id,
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
                        EvidencePhoto(
                            tenant_id=tenant_id,
                            project_id=project_id,
                            position=position,
                            **photo.model_dump(),
                        )
                        for position, photo in enumerate(evidence.photos)
                    ],
                )
            )

        await self.session.commit()
