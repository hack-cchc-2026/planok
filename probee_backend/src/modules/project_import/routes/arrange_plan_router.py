from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.clients.tenant_llm_factory import get_llm_client_for_tenant, is_tenant_llm_ready
from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.plan_sheet.repositories.count_zone_work_items_repository import CountZoneWorkItemsRepository
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.replace_sheet_zones_repository import ReplaceSheetZonesRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project, sheet_image_store
from src.modules.plan_sheet.services.create_plan_sheet_service import CreatePlanSheetService
from src.modules.plan_sheet.services.replace_sheet_zones_service import ReplaceSheetZonesService
from src.modules.plan_sheet.services.add_sheet_layer_service import AddSheetLayerService
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.project_import.services.arrange_plan_after_import_service import ArrangePlanAfterImportService
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.arrange_plan_schemas import ArrangePlanResultSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project-import"])


# Después de guardar las partidas: arma la lámina con el plano cargado, ubica las partidas en sus recintos y
# redacta criterios de calidad. Se puede repetir sin duplicar la lámina.
@router.post(
    "/projects/{project_id}/imports/arrange-plan",
    response_model=ArrangePlanResultSchema,
    status_code=status.HTTP_200_OK,
)
async def arrange_plan_after_import(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ArrangePlanResultSchema:
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)
    # Sin asistente en la organización (módulo apagado o sin modelo listo) se usan solo las reglas.
    has_assistant = tenant is not None and Module.ASSISTANT.value in tenant.enabled_modules and is_tenant_llm_ready(tenant)
    storage = get_storage_client()
    return await ArrangePlanAfterImportService(
        editable_project(session),
        ListProjectDocumentsRepository(session),
        ListPlanSheetsRepository(session),
        ListZonesRepository(session),
        ListWorkItemsRepository(session),
        CreatePlanSheetService(
            editable_project(session),
            ListPlanSheetsRepository(session),
            sheet_image_store(session),
            SavePlanEntityRepository(session),
        ),
        ReplaceSheetZonesService(
            editable_project(session),
            FindPlanSheetRepository(session),
            ListZonesRepository(session),
            CountZoneWorkItemsRepository(session),
            ReplaceSheetZonesRepository(session),
            ListSheetLayersRepository(session),
        ),
        SaveWorkItemRepository(session),
        AddSheetLayerService(
            editable_project(session),
            FindPlanSheetRepository(session),
            ListSheetLayersRepository(session),
            sheet_image_store(session),
            SavePlanEntityRepository(session),
        ),
        ListSheetLayersRepository(session),
        storage,
        lambda: get_llm_client_for_tenant(tenant) if has_assistant else None,
    ).execute(principal, project_id, datetime.now(timezone.utc))
