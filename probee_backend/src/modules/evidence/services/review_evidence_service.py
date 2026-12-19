from datetime import datetime, timezone

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.find_evidence_repository import FindEvidenceRepository
from src.modules.evidence.repositories.save_evidence_repository import SaveEvidenceRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.files.resolve_photo_urls_helper import resolve_photo_urls
from src.shared.schemas.evidence_command_schemas import ReviewEvidenceInputSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class ReviewEvidenceService:
    """Una persona confirma o rechaza una evidencia pendiente. Rechazar exige motivo (T6)."""

    def __init__(
        self,
        find_evidence_repository: FindEvidenceRepository,
        find_project_repository: FindProjectRepository,
        save_evidence_repository: SaveEvidenceRepository,
    ):
        self.find_evidence_repository = find_evidence_repository
        self.find_project_repository = find_project_repository
        self.save_evidence_repository = save_evidence_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        evidence_id: str,
        request: ReviewEvidenceInputSchema,
        now: datetime,
    ) -> EvidenceSchema:
        reason = (request.rejection_reason or "").strip()
        if request.decision == EvidenceStatus.REJECTED.value and not reason:
            raise BadRequestException("Escribe el motivo del rechazo", "rejectionReason")

        evidence = await self.find_evidence_repository.execute(principal.tenant_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")
        if evidence.status != EvidenceStatus.PENDING.value:
            raise ConflictException("La evidencia ya fue revisada", "status")

        project = await self.find_project_repository.execute(principal.tenant_id)
        if project is None:
            raise NotFoundException("No hay un proyecto cargado")

        # La fecha de verificación usa la fecha simulada del proyecto con la hora real (decisión del MVP).
        evidence.status = request.decision
        evidence.reviewed_by = principal.name
        evidence.reviewed_at = datetime.combine(project.simulated_today, now.timetz()).astimezone(timezone.utc)
        evidence.rejection_reason = reason if request.decision == EvidenceStatus.REJECTED.value else None

        evidence = await self.save_evidence_repository.execute(evidence)
        return resolve_photo_urls(EvidenceSchema.model_validate(evidence), principal.tenant_id, now)
