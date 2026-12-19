from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_roles_guard import require_roles
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.evidence.services.list_evidences_service import ListEvidencesService
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema
from src.shared.schemas.evidence_schema import EvidenceSchema

router = APIRouter(tags=["evidence"])


@router.get(
    "/evidences",
    response_model=list[EvidenceSchema],
    status_code=status.HTTP_200_OK,
)
async def list_evidences(
    status_filter: EvidenceStatus | None = Query(default=None, alias="status"),
    work_item_id: str | None = Query(default=None, alias="workItemId"),
    actor: ActorSchema = Depends(require_roles(*Role)),
    session: AsyncSession = Depends(get_session),
) -> list[EvidenceSchema]:
    list_evidences_service = ListEvidencesService(ListEvidencesRepository(session))

    return await list_evidences_service.execute(status_filter, work_item_id)
