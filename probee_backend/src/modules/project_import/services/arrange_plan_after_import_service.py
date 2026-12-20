from collections.abc import Callable
from datetime import datetime
from pathlib import PurePath

from src.core.clients.llm_client import LlmClient, LlmUnavailableError
from src.core.clients.storage_client import StorageClient
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.criteria.services.add_quality_criteria_with_model_service import AddQualityCriteriaWithModelService
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.services.add_sheet_layer_service import AddSheetLayerService
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.services.create_plan_sheet_service import CreatePlanSheetService
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.plan_sheet.services.replace_sheet_zones_service import ReplaceSheetZonesService
from src.modules.project.models.work_item_model import WorkItem
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.shared.constants.arrange_plan_constants import (
    MAX_ARRANGE_MODEL_TOKENS,
    LAYER_FAILED_MESSAGE,
    MODEL_BATCH_SIZE,
    MODEL_FAILED_MESSAGE,
    NO_ASSISTANT_MESSAGE,
    NO_PLAN_DOCUMENT_MESSAGE,
    NO_ZONES_MESSAGE,
    UNREADABLE_PLAN_MESSAGE,
)
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.enums.zone_match_confidence_enum import ZoneMatchConfidence
from src.shared.helpers.imports.pick_latest_documents_helper import pick_latest_documents
from src.shared.helpers.plans.infer_layer_discipline_helper import infer_layer_discipline
from src.shared.helpers.plans.suggest_zone_assignments_helper import (
    SuggestionWorkItem,
    SuggestionZone,
    suggest_zone_assignments,
)
from src.shared.helpers.plans.zone_model_prompt_helper import (
    SYSTEM_PROMPT as ZONE_SYSTEM_PROMPT,
    build_zone_request,
    parse_zone_reply,
)
from src.shared.schemas.arrange_plan_schemas import ArrangePlanResultSchema
from src.shared.schemas.plan_sheet_schemas import ReplaceSheetZonesSchema, SheetZoneInputSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def _batches(items: list, size: int):
    for start in range(0, len(items), size):
        yield items[start : start + size]


class ArrangePlanAfterImportService:
    """Con las partidas ya guardadas: arma la lámina con el plano cargado, ubica cada partida en su recinto y
    redacta criterios de calidad.

    Las reglas deciden lo que pueden. El modelo de la organización (si hay) ubica solo las partidas dudosas y redacta
    los criterios; su respuesta se valida contra los ids reales. Nada de esto decide avance ni pago, y todo se corrige
    después en la vista del plano. Si algo falla queda una advertencia: las partidas ya están guardadas.
    """

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_project_documents_repository: ListProjectDocumentsRepository,
        list_plan_sheets_repository: ListPlanSheetsRepository,
        list_zones_repository: ListZonesRepository,
        list_work_items_repository: ListWorkItemsRepository,
        create_plan_sheet_service: CreatePlanSheetService,
        replace_sheet_zones_service: ReplaceSheetZonesService,
        save_work_item_repository: SaveWorkItemRepository,
        add_sheet_layer_service: AddSheetLayerService,
        list_sheet_layers_repository: ListSheetLayersRepository,
        storage: StorageClient,
        get_llm: Callable[[], LlmClient | None],
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_project_documents_repository = list_project_documents_repository
        self.list_plan_sheets_repository = list_plan_sheets_repository
        self.list_zones_repository = list_zones_repository
        self.list_work_items_repository = list_work_items_repository
        self.create_plan_sheet_service = create_plan_sheet_service
        self.replace_sheet_zones_service = replace_sheet_zones_service
        self.save_work_item_repository = save_work_item_repository
        self.add_sheet_layer_service = add_sheet_layer_service
        self.list_sheet_layers_repository = list_sheet_layers_repository
        self.storage = storage
        self.get_llm = get_llm

    async def execute(self, principal: TenantPrincipalSchema, project_id: str, now: datetime) -> ArrangePlanResultSchema:
        tenant_id = principal.tenant_id
        project = await self.find_editable_project_service.execute(tenant_id, project_id)
        result = ArrangePlanResultSchema()
        warnings: list[str] = []

        work_items = await self.list_work_items_repository.execute(tenant_id, project_id)
        result.work_items = len(work_items)
        llm = self.get_llm()
        if llm is None:
            warnings.append(NO_ASSISTANT_MESSAGE)

        result.sheet_id = await self._ensure_sheet(principal, project_id, warnings, now)
        if result.sheet_id:
            result.layers = await self._add_specialty_layers(principal, project_id, result.sheet_id, warnings, now)
        zones = [zone for zone in await self.list_zones_repository.execute(tenant_id, project_id) if zone.sheet_id]
        result.zones = len(zones)
        if result.sheet_id and not zones:
            warnings.append(NO_ZONES_MESSAGE)

        changed: dict[str, WorkItem] = {}
        if zones:
            await self._assign_zones(work_items, zones, llm, result, changed, warnings)
        else:
            result.unassigned = sum(1 for item in work_items if item.zone_id is None and item.kind == WorkItemKind.PAYMENT.value)

        if llm is not None:
            for work_item in await AddQualityCriteriaWithModelService(llm).execute(project.name, work_items, warnings):
                changed[work_item.id] = work_item
                result.work_items_with_new_criteria += 1

        for work_item in changed.values():
            await self.save_work_item_repository.execute(work_item)
        result.used_model = llm is not None and (result.assigned_by_model > 0 or result.work_items_with_new_criteria > 0)
        result.warnings = warnings
        return result

    async def _ensure_sheet(
        self, principal: TenantPrincipalSchema, project_id: str, warnings: list[str], now: datetime
    ) -> str | None:
        tenant_id = principal.tenant_id
        sheets = await self.list_plan_sheets_repository.execute(tenant_id, project_id)
        if sheets:
            return sheets[0].id

        rows = await self.list_project_documents_repository.execute(tenant_id, project_id)
        plan_file = pick_latest_documents([(document.doc_type, stored_file) for document, stored_file in rows]).get(
            ProjectDocumentType.PLAN
        )
        if plan_file is None:
            warnings.append(NO_PLAN_DOCUMENT_MESSAGE)
            return None

        try:
            data = await self.storage.load(plan_file.storage_key)
            name = PurePath(plan_file.filename).stem[:100] or "Planta"
            sheet = await self.create_plan_sheet_service.execute(
                principal, project_id, data, plan_file.filename, name, None, [], None, now
            )
            if sheet.proposed_zones:
                await self.replace_sheet_zones_service.execute(
                    tenant_id,
                    project_id,
                    sheet.id,
                    ReplaceSheetZonesSchema(
                        zones=[SheetZoneInputSchema(name=zone.name, floor_plan=zone.floor_plan) for zone in sheet.proposed_zones]
                    ),
                    now,
                )
        except (BadRequestException, ConflictException, NotFoundException, ValueError) as error:
            warnings.append(UNREADABLE_PLAN_MESSAGE.format(error=str(error)))
            return None
        return sheet.id

    async def _add_specialty_layers(
        self, principal: TenantPrincipalSchema, project_id: str, sheet_id: str, warnings: list[str], now: datetime
    ) -> int:
        """Agrega como capas los documentos de especialidad cargados que aún no son capa de la lámina."""
        tenant_id = principal.tenant_id
        existing = {layer.name for layer in await self.list_sheet_layers_repository.execute(tenant_id, project_id) if layer.sheet_id == sheet_id}
        rows = await self.list_project_documents_repository.execute(tenant_id, project_id)
        added = 0
        seen: set[str] = set()
        # Del más nuevo al más antiguo: de cada nombre de archivo se usa la última versión.
        for document, stored_file in rows:
            if document.doc_type != ProjectDocumentType.SPECIALTY.value:
                continue
            name = PurePath(stored_file.filename).stem[:100] or "Especialidad"
            if name in existing or name in seen:
                continue
            seen.add(name)
            try:
                data = await self.storage.load(stored_file.storage_key)
                await self.add_sheet_layer_service.execute(
                    principal, project_id, sheet_id, data, stored_file.filename, name,
                    infer_layer_discipline(stored_file.filename), None, now,
                )
                added += 1
            except (BadRequestException, ConflictException, NotFoundException, ValueError) as error:
                warnings.append(LAYER_FAILED_MESSAGE.format(name=name, error=str(error)))
        return added

    async def _assign_zones(self, work_items, zones, llm, result, changed, warnings) -> None:
        # Los hitos y actividades de control no se ubican en un recinto: no tienen peso ni evidencia propia.
        pending = [item for item in work_items if item.zone_id is None and item.kind == WorkItemKind.PAYMENT.value]
        suggestions = suggest_zone_assignments(
            [SuggestionWorkItem(item.id, item.name) for item in pending],
            [SuggestionZone(zone.id, zone.name) for zone in zones],
        )
        by_id = {item.id: item for item in pending}
        doubtful: list[WorkItem] = []
        for suggestion in suggestions:
            item = by_id[suggestion.work_item_id]
            if suggestion.confidence == ZoneMatchConfidence.NONE:
                doubtful.append(item)
                continue
            item.zone_id = suggestion.zone_id
            changed[item.id] = item
            result.assigned += 1

        if doubtful and llm is not None:
            zone_ids = {zone.id for zone in zones}
            zone_list = [{"id": zone.id, "name": zone.name} for zone in zones]
            for batch in _batches(doubtful, MODEL_BATCH_SIZE):
                reply = await self._ask(llm, ZONE_SYSTEM_PROMPT, build_zone_request(
                    [{"id": item.id, "name": item.name, "chapter": item.chapter} for item in batch], zone_list
                ), warnings)
                chosen = parse_zone_reply(reply or "", {item.id for item in batch}, zone_ids) or {}
                for item in batch:
                    if item.id in chosen:
                        item.zone_id = chosen[item.id]
                        changed[item.id] = item
                        result.assigned += 1
                        result.assigned_by_model += 1

        result.unassigned = sum(1 for item in work_items if item.zone_id is None and item.kind == WorkItemKind.PAYMENT.value)

    async def _ask(self, llm: LlmClient, system: str, request: str, warnings: list[str]) -> str | None:
        messages = [{"role": "user", "content": [{"text": request}]}]
        try:
            response = await llm.converse(system, messages, [], MAX_ARRANGE_MODEL_TOKENS)
        except LlmUnavailableError as error:
            message = MODEL_FAILED_MESSAGE.format(error=error.message)
            if message not in warnings:
                warnings.append(message)
            return None
        return "".join(block.get("text", "") for block in response.get("message", {}).get("content", []))
