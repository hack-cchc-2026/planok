from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.files.resolve_photo_urls_helper import resolve_photo_urls
from src.shared.helpers.evidence.resolve_evidence_review_helper import (
    resolve_evidence_review,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class ReviewEvidenceService:
    def __init__(
        self,
        find_evidence_by_id_repository: FindEvidenceByIdRepository,
        find_project_repository: FindProjectRepository,
        update_evidence_review_repository: UpdateEvidenceReviewRepository,
    ):
        self.find_evidence_by_id_repository = find_evidence_by_id_repository
        self.find_project_repository = find_project_repository
        self.update_evidence_review_repository = update_evidence_review_repository

    async def execute(
        self,
        evidence_id: str,
        actor: TenantPrincipalSchema,
        review: ReviewEvidenceSchema,
    ) -> EvidenceSchema:
        evidence = await self.find_evidence_by_id_repository.execute(actor.tenant_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")

        project = await self.find_project_repository.execute(actor.tenant_id)
        if project is None:
            raise NotFoundException("No hay un proyecto cargado")

        evidence_review = resolve_evidence_review(
            EvidenceStatus(evidence.status),
            review,
            actor.name,
            project.simulated_today,
            get_utc_now(),
        )
        updated_evidence = await self.update_evidence_review_repository.execute(
            evidence,
            evidence_review,
        )

        return resolve_photo_urls(EvidenceSchema.model_validate(updated_evidence), actor.tenant_id, get_utc_now())
