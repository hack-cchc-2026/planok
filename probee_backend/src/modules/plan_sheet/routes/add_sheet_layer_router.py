from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project, sheet_image_store
from src.modules.plan_sheet.services.add_sheet_layer_service import AddSheetLayerService
from src.shared.constants.file_constants import MAX_DOCUMENT_BYTES
from src.shared.enums.layer_discipline_enum import LayerDiscipline
from src.shared.schemas.plan_sheet_schemas import SheetLayerSchema

router = APIRouter(tags=["plan-sheets"])


@router.post(
    "/projects/{project_id}/sheets/{sheet_id}/layers",
    response_model=SheetLayerSchema,
    status_code=status.HTTP_201_CREATED,
)
async def add_sheet_layer(
    project_id: str,
    sheet_id: str,
    file: UploadFile = File(...),
    name: str = Form(min_length=1, max_length=100),
    discipline: LayerDiscipline = Form(...),
    page: int | None = Form(default=None, ge=1, le=500),
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> SheetLayerSchema:
    data = await file.read(MAX_DOCUMENT_BYTES + 1)
    return await AddSheetLayerService(
        editable_project(session),
        FindPlanSheetRepository(session),
        ListSheetLayersRepository(session),
        sheet_image_store(session),
        SavePlanEntityRepository(session),
    ).execute(
        principal, project_id, sheet_id, data, file.filename, name.strip(), discipline, page, datetime.now(timezone.utc)
    )
