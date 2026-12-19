from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.find_evidence_by_id_repository import FindEvidenceByIdRepository
from src.modules.evidence.repositories.update_evidence_details_repository import (
    UpdateEvidenceDetailsRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.result_enum import Result
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


class UpdateEvidenceService:
    """Corrige el resultado, los criterios o el comentario de una evidencia que sigue pendiente.

    Las fotos, la ubicación y las banderas no se pueden cambiar. Solo la corrige quien la registró
    o quien puede revisar; una evidencia ya revisada queda fija.
    """

    def __init__(
        self,
        find_evidence_by_id_repository: FindEvidenceByIdRepository,
        find_work_item_by_id_repository: FindWorkItemByIdRepository,
        update_evidence_details_repository: UpdateEvidenceDetailsRepository,
    ):
        self.find_evidence_by_id_repository = find_evidence_by_id_repository
        self.find_work_item_by_id_repository = find_work_item_by_id_repository
        self.update_evidence_details_repository = update_evidence_details_repository

    async def execute(
        self,
        actor: TenantPrincipalSchema,
        project_id: str,
        evidence_id: str,
        result: Result | None,
        criteria_met: list[str] | None,
        comment: str | None,
    ):
        evidence = await self.find_evidence_by_id_repository.execute(actor.tenant_id, project_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")
        if evidence.status != EvidenceStatus.PENDING.value:
            raise ConflictException("Solo se puede corregir una evidencia pendiente de revisión")
        is_author = evidence.auditor == actor.name
        if not is_author and not actor.has_permission(Module.REVIEW, PermissionAction.APPROVE):
            raise ForbiddenException("Solo quien registró la evidencia o quien puede revisar puede corregirla")
        if result is None and criteria_met is None and comment is None:
            raise BadRequestException("Indica qué quieres corregir: result, criteriaMet o comment", "result")

        new_criteria = evidence.criteria_met if criteria_met is None else criteria_met
        if criteria_met is not None:
            work_item_model = await self.find_work_item_by_id_repository.execute(
                actor.tenant_id, project_id, evidence.work_item_id
            )
            if work_item_model is None:
                raise BadRequestException("La partida no existe", "workItemId")
            allowed = WorkItemSchema.model_validate(work_item_model).criteria
            if any(criterion not in allowed for criterion in criteria_met):
                raise BadRequestException("Hay criterios que no pertenecen a la partida", "criteriaMet")
        new_comment = evidence.comment if comment is None else comment.strip()
        if len(new_comment) > MAX_COMMENT_LENGTH:
            raise BadRequestException(f"El comentario puede tener hasta {MAX_COMMENT_LENGTH} caracteres", "comment")

        return await self.update_evidence_details_repository.execute(
            evidence,
            (result or Result(evidence.result)).value,
            list(new_criteria),
            new_comment,
        )
