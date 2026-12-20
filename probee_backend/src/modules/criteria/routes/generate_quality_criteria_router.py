from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.tenant_llm_factory import get_llm_client_for_tenant, is_tenant_llm_ready
from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.criteria.services.generate_quality_criteria_service import GenerateQualityCriteriaService
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.criteria_proposal_schemas import QualityCriteriaResultSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["criteria"])


# Criterios de calidad generales para las partidas sin criterios; no necesita planos. Se aceptan de una vez, marcados
# «Sugerido por IA».
@router.post(
    "/projects/{project_id}/quality-criteria",
    response_model=QualityCriteriaResultSchema,
    status_code=status.HTTP_200_OK,
)
async def generate_quality_criteria(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> QualityCriteriaResultSchema:
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)
    has_assistant = tenant is not None and Module.ASSISTANT.value in tenant.enabled_modules and is_tenant_llm_ready(tenant)
    return await GenerateQualityCriteriaService(
        editable_project(session),
        ListWorkItemsRepository(session),
        SaveWorkItemRepository(session),
        lambda: get_llm_client_for_tenant(tenant) if has_assistant else None,
    ).execute(principal.tenant_id, project_id)
