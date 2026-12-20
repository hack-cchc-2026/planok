from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.core.guards.require_permission_guard import require_permission
from src.modules.evidence.repositories.create_evidence_repository import (
    CreateEvidenceRepository,
)
from src.modules.evidence.repositories.list_photos_repository import ListPhotosRepository
from src.modules.evidence.routes.read_evidence_upload_dependency import read_evidence_upload
from src.modules.evidence.services.create_evidence_service import CreateEvidenceService
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import (
    FindWorkItemByIdRepository,
)
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.services.storage.save_photo_service import SavePhotoService

router = APIRouter(tags=["evidence"])


def build_create_evidence_service(request: Request, session: AsyncSession) -> CreateEvidenceService:
    return CreateEvidenceService(
        FindWorkItemByIdRepository(session),
        FindProjectRepository(session),
        ListPhotosRepository(session),
        CreateEvidenceRepository(session),
        SavePhotoService(request.app.state.storage_client),
    )


@router.post(
    "/projects/{project_id}/evidences",
    response_model=EvidenceSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_evidence(
    project_id: str,
    request: Request,
    # El permiso va antes del formulario: sin permiso responde 403 sin leer las fotos.
    actor: TenantPrincipalSchema = Depends(require_project_permission(Module.EVIDENCE, PermissionAction.WRITE)),
    upload: EvidenceUploadSchema = Depends(read_evidence_upload),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    return await build_create_evidence_service(request, session).execute(actor, project_id, upload)


@router.post(
    "/evidences",
    response_model=EvidenceSchema,
    status_code=status.HTTP_201_CREATED,
    deprecated=True,
    summary="Registra una evidencia en el primer proyecto activo (usa /projects/{projectId}/evidences)",
)
async def create_evidence_in_default_project(
    request: Request,
    # El permiso va antes del formulario: sin permiso responde 403 sin leer las fotos.
    actor: TenantPrincipalSchema = Depends(require_permission(Module.EVIDENCE, PermissionAction.WRITE)),
    upload: EvidenceUploadSchema = Depends(read_evidence_upload),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(actor.tenant_id)
    return await build_create_evidence_service(request, session).execute(actor, project.id, upload)
