from datetime import datetime
from uuid import uuid4

from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.plan_sheet.services.store_sheet_image_service import StoreSheetImageService
from src.modules.project.models.plan_sheet_model import PlanSheet
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.plans.build_plan_sheet_schema_helper import build_plan_sheet_schema
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class CreatePlanSheetService:
    """Agrega una lámina de planta: la página de un PDF, una imagen o un DXF, con los pisos que cubre."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_plan_sheets_repository: ListPlanSheetsRepository,
        store_sheet_image_service: StoreSheetImageService,
        save_plan_entity_repository: SavePlanEntityRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_plan_sheets_repository = list_plan_sheets_repository
        self.store_sheet_image_service = store_sheet_image_service
        self.save_plan_entity_repository = save_plan_entity_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        data: bytes,
        filename: str | None,
        name: str,
        code: str | None,
        levels: list[int],
        page: int | None,
        now: datetime,
    ) -> PlanSheetSchema:
        await self.find_editable_project_service.execute(principal.tenant_id, project_id)
        existing = await self.list_plan_sheets_repository.execute(principal.tenant_id, project_id)
        stored = await self.store_sheet_image_service.execute(
            principal, project_id, data, filename, page, ProjectDocumentType.PLAN, now
        )
        sheet = await self.save_plan_entity_repository.execute(
            PlanSheet(
                tenant_id=principal.tenant_id,
                project_id=project_id,
                id=f"L-{uuid4().hex[:8]}",
                name=name,
                code=code or None,
                levels=sorted(set(levels)),
                proposed_zones=stored.rendered.proposed_zones,
                frame=stored.rendered.frame,
                image_file_id=stored.image.id,
                source_file_id=stored.source.id,
                source_page=page if stored.source.kind == "pdf" else None,
                width=stored.rendered.width,
                height=stored.rendered.height,
                position=len(existing),
                created_at=now,
            )
        )
        return build_plan_sheet_schema(sheet, [], [], now)
