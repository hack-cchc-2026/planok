from datetime import datetime
from uuid import uuid4

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.plan_sheet.services.store_sheet_image_service import StoreSheetImageService
from src.modules.project.models.sheet_layer_model import SheetLayer
from src.shared.constants.plan_sheet_constants import LAYER_COLORS, SHEET_NOT_FOUND_MESSAGE
from src.shared.enums.layer_discipline_enum import LayerDiscipline
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.plans.build_plan_sheet_schema_helper import build_sheet_layer_schema
from src.shared.schemas.plan_sheet_schemas import SheetLayerSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class AddSheetLayerService:
    """Agrega una capa de especialidad a una lámina. Debe tener el mismo encuadre que la planta."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        find_plan_sheet_repository: FindPlanSheetRepository,
        list_sheet_layers_repository: ListSheetLayersRepository,
        store_sheet_image_service: StoreSheetImageService,
        save_plan_entity_repository: SavePlanEntityRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.find_plan_sheet_repository = find_plan_sheet_repository
        self.list_sheet_layers_repository = list_sheet_layers_repository
        self.store_sheet_image_service = store_sheet_image_service
        self.save_plan_entity_repository = save_plan_entity_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        sheet_id: str,
        data: bytes,
        filename: str | None,
        name: str,
        discipline: LayerDiscipline,
        page: int | None,
        now: datetime,
    ) -> SheetLayerSchema:
        await self.find_editable_project_service.execute(principal.tenant_id, project_id)
        sheet = await self.find_plan_sheet_repository.execute(principal.tenant_id, project_id, sheet_id)
        if sheet is None:
            raise NotFoundException(SHEET_NOT_FOUND_MESSAGE)

        layers = await self.list_sheet_layers_repository.execute(principal.tenant_id, project_id)
        stored = await self.store_sheet_image_service.execute(
            principal,
            project_id,
            data,
            filename,
            page,
            ProjectDocumentType.SPECIALTY,
            now,
            frame=sheet.frame,
            line_color=LAYER_COLORS[discipline],
        )
        layer = await self.save_plan_entity_repository.execute(
            SheetLayer(
                tenant_id=principal.tenant_id,
                project_id=project_id,
                id=f"C-{uuid4().hex[:8]}",
                sheet_id=sheet_id,
                name=name,
                discipline=discipline.value,
                image_file_id=stored.image.id,
                source_file_id=stored.source.id,
                source_page=page if stored.source.kind == "pdf" else None,
                width=stored.rendered.width,
                height=stored.rendered.height,
                position=len([existing for existing in layers if existing.sheet_id == sheet_id]),
                created_at=now,
            )
        )
        return build_sheet_layer_schema(layer, now)
