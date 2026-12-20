from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto
from src.shared.schemas.evidence_schema import EvidenceSchema


class CreateEvidenceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, evidence: EvidenceSchema) -> None:
        self.session.add(
            Evidence(
                tenant_id=tenant_id,
                project_id=project_id,
                id=evidence.id,
                work_item_id=evidence.work_item_id,
                auditor=evidence.auditor,
                auditor_company=evidence.auditor_company,
                result=evidence.result.value,
                criteria_met=evidence.criteria_met,
                comment=evidence.comment,
                flags=[flag.value for flag in evidence.flags],
                status=evidence.status.value,
                registered_at=evidence.registered_at,
                reviewed_by=evidence.reviewed_by,
                reviewed_by_company=evidence.reviewed_by_company,
                reviewed_at=evidence.reviewed_at,
                rejection_reason=evidence.rejection_reason,
                progress_pct=evidence.progress_pct,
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
