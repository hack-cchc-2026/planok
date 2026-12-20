from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.clients.tenant_llm_factory import get_llm_client_for_tenant, is_tenant_llm_ready
from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.repositories.save_criteria_changes_repository import SaveCriteriaChangesRepository
from src.modules.criteria.services.generate_criteria_proposals_service import GenerateCriteriaProposalsService
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.criteria_proposal_schemas import GenerateCriteriaResultSchema, GenerateCriteriaSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["criteria"])


@router.post(
    "/projects/{project_id}/criteria-proposals",
    response_model=GenerateCriteriaResultSchema,
    status_code=status.HTTP_201_CREATED,
)
async def generate_criteria_proposals(
    project_id: str,
    request: GenerateCriteriaSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> GenerateCriteriaResultSchema:
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)
    # Sin asistente en la organización (módulo apagado o sin modelo listo) se usan solo las reglas.
    has_assistant = tenant is not None and Module.ASSISTANT.value in tenant.enabled_modules and is_tenant_llm_ready(tenant)
    return await GenerateCriteriaProposalsService(
        editable_project(session),
        ListPlanSheetsRepository(session),
        ListSheetLayersRepository(session),
        ListProjectDocumentsRepository(session),
        ListWorkItemsRepository(session),
        ListCriteriaProposalsRepository(session),
        SaveCriteriaChangesRepository(session),
        get_storage_client(),
        lambda: get_llm_client_for_tenant(tenant) if has_assistant else None,
    ).execute(principal, project_id, request, datetime.now(timezone.utc))
