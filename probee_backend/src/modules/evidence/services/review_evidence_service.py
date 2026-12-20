from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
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
        find_work_item_by_id_repository: FindWorkItemByIdRepository,
    ):
        self.find_evidence_by_id_repository = find_evidence_by_id_repository
        self.find_project_repository = find_project_repository
        self.update_evidence_review_repository = update_evidence_review_repository
        self.find_work_item_by_id_repository = find_work_item_by_id_repository

    async def execute(
        self,
        project_id: str,
        evidence_id: str,
        actor: TenantPrincipalSchema,
        review: ReviewEvidenceSchema,
    ) -> EvidenceSchema:
        project_model = await self.find_project_repository.execute(actor.tenant_id, project_id)
        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        evidence = await self.find_evidence_by_id_repository.execute(actor.tenant_id, project_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")

        if review.result is not None and review.status != EvidenceStatus.VERIFIED:
            raise BadRequestException("El resultado solo se puede cambiar al confirmar la evidencia", "result")

        now = get_utc_now()
        evidence_review = resolve_evidence_review(
            EvidenceStatus(evidence.status),
            review,
            actor.name,
            resolve_project_today(build_project_schema(project_model), now),
            now,
        )
        if review.result is not None and review.result.value != evidence.result:
            evidence_review.result = review.result
            if review.result == Result.COMPLIES:
                # Una partida que cumple tiene todos sus criterios cumplidos.
                work_item = await self.find_work_item_by_id_repository.execute(
                    actor.tenant_id, project_id, evidence.work_item_id
                )
                if work_item is None:
                    raise NotFoundException("No se encontró la partida de la evidencia")
                evidence_review.criteria_met = list(work_item.criteria)
        if evidence_review.reviewed_by is not None:
            evidence_review.reviewed_by_company = actor.company
        if evidence_review.status == EvidenceStatus.VERIFIED:
            evidence_review.progress_pct = resolve_evidence_progress(project_model.payment_mode, review.progress_pct)
        updated_evidence = await self.update_evidence_review_repository.execute(
            evidence,
            evidence_review,
        )

        return resolve_photo_urls(EvidenceSchema.model_validate(updated_evidence), actor.tenant_id, now)
