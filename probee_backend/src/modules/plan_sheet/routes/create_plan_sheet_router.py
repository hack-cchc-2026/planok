from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.routes.parse_levels_form import parse_levels_form
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project, sheet_image_store
from src.modules.plan_sheet.services.create_plan_sheet_service import CreatePlanSheetService
from src.shared.constants.file_constants import MAX_DOCUMENT_BYTES
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema

router = APIRouter(tags=["plan-sheets"])


@router.post("/projects/{project_id}/sheets", response_model=PlanSheetSchema, status_code=status.HTTP_201_CREATED)
async def create_plan_sheet(
    project_id: str,
    file: UploadFile = File(...),
    name: str = Form(min_length=1, max_length=100),
    code: str = Form(default="", max_length=30),
    # Pisos que cubre, separados por comas ("2,3,4"); vacío si es una sola planta.
    levels: str = Form(default="", max_length=2000),
    # Página del PDF, desde 1; se ignora en imágenes y DXF.
    page: int | None = Form(default=None, ge=1, le=500),
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> PlanSheetSchema:
    data = await file.read(MAX_DOCUMENT_BYTES + 1)
    return await CreatePlanSheetService(
        editable_project(session),
        ListPlanSheetsRepository(session),
        sheet_image_store(session),
        SavePlanEntityRepository(session),
    ).execute(
        principal, project_id, data, file.filename, name.strip(), code.strip() or None,
        parse_levels_form(levels), page, datetime.now(timezone.utc),
    )
