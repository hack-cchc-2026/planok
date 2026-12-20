import asyncio
from datetime import datetime

from src.core.clients.storage_client import StorageClient
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.models.budget_chapter_model import BudgetChapter
from src.modules.project.models.budget_item_model import BudgetItem
from src.modules.project.models.work_item_model import WorkItem
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.count_project_evidences_repository import CountProjectEvidencesRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.project_import.repositories.replace_project_plan_repository import ReplaceProjectPlanRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.constants.project_import_constants import IMPORT_WITH_EVIDENCES_MESSAGE
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.imports.cached_transcription_helper import cached_transcription
from src.shared.helpers.imports.pdf_transcription_prompt_helper import KIND_BUDGET
from src.shared.helpers.imports.pick_latest_documents_helper import pick_latest_documents
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_pdf_transcription_helper import budget_from_transcription
from src.shared.helpers.imports.validate_import_work_items_helper import validate_import_work_items
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.ensure_project_is_draft_helper import ensure_project_is_draft
from src.core.clients.geocoding_client import get_geocoding_client
from src.shared.helpers.project.locate_project_helper import is_geofence_set, locate_project_from_address
from src.shared.helpers.project.normalize_project_address_helper import normalize_project_address
from src.shared.helpers.project.validate_project_dates_helper import validate_project_dates
from src.shared.helpers.project.hide_contract_amounts_helper import can_see_amounts
from src.shared.schemas.import_proposal_schemas import ApplyImportSchema
from src.shared.schemas.import_read_schemas import BudgetReadSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

CONTRACT_FIELDS = (
    "owner_name", "contractor_name", "contract_mode", "retention_pct",
    "currency", "uf_value", "vat_pct", "overhead_pct", "profit_pct",
)


def _budget_models(tenant_id: str, project_id: str, budget: BudgetReadSchema) -> tuple[list[BudgetChapter], list[BudgetItem]]:
    chapters = [
        BudgetChapter(
            tenant_id=tenant_id,
            project_id=project_id,
            id=f"C{chapter.code}"[:50],
            code=chapter.code[:30],
            name=chapter.name[:300],
            position=position,
            direct_cost=chapter.direct_cost,
        )
        for position, chapter in enumerate(budget.chapters)
    ]
    chapter_ids = {chapter.code: chapter.id for chapter in chapters}
    used_ids: set[str] = set()
    items = []
    for position, item in enumerate(budget.items):
        item_id = item.code[:46]
        suffix = 2
        while item_id in used_ids:
            item_id, suffix = f"{item.code[:44]}-{suffix}", suffix + 1
        used_ids.add(item_id)
        items.append(
            BudgetItem(
                tenant_id=tenant_id,
                project_id=project_id,
                id=item_id,
                chapter_id=chapter_ids[item.chapter_code],
                code=item.code[:30],
                description=item.description[:500],
                unit=item.unit[:20] if item.unit else None,
                quantity=item.quantity,
                unit_price=item.unit_price,
                total=item.total,
                source=item.source[:200],
                position=position,
            )
        )
    return chapters, items


class ApplyImportService:
    """Guarda en el proyecto en borrador las partidas revisadas, el presupuesto y los datos del contrato."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        count_project_evidences_repository: CountProjectEvidencesRepository,
        list_project_documents_repository: ListProjectDocumentsRepository,
        replace_project_plan_repository: ReplaceProjectPlanRepository,
        storage: StorageClient,
    ):
        self.find_project_repository = find_project_repository
        self.count_project_evidences_repository = count_project_evidences_repository
        self.list_project_documents_repository = list_project_documents_repository
        self.replace_project_plan_repository = replace_project_plan_repository
        self.storage = storage

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        request: ApplyImportSchema,
        now: datetime,
    ) -> ProjectSchema:
        tenant_id = principal.tenant_id
        project = await self.find_project_repository.execute(tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_is_draft(project.status)
        if await self.count_project_evidences_repository.execute(tenant_id, project_id) > 0:
            raise ConflictException(IMPORT_WITH_EVIDENCES_MESSAGE)

        validate_import_work_items(request.work_items)
        data = request.project
        validate_project_dates(data.start_date, data.end_date)

        if data.name is not None:
            name = data.name.strip()
            if not name:
                raise BadRequestException("Escribe el nombre del proyecto", "project.name")
            project.name = name
        if project.address != normalize_project_address(data.address) or not is_geofence_set(project.geofence_lat, project.geofence_lon):
            project.address = normalize_project_address(data.address)
            # La obra se ubica desde la dirección de la ficha; si no se encuentra, queda sin ubicar (borrador).
            await locate_project_from_address(project, get_geocoding_client())
        project.start_date = data.start_date
        project.end_date = data.end_date
        project.cutoff_date = data.cutoff_date
        previous_uf_value = project.uf_value
        for field in CONTRACT_FIELDS:
            setattr(project, field, getattr(data, field))

        chapters: list[BudgetChapter] = []
        items: list[BudgetItem] = []
        rows = await self.list_project_documents_repository.execute(tenant_id, project_id)
        budget_file = pick_latest_documents([(document.doc_type, stored_file) for document, stored_file in rows]).get(
            ProjectDocumentType.BUDGET
        )
        budget = None
        if budget_file is not None and budget_file.kind == FileKind.PDF.value:
            # Un presupuesto en PDF se toma de lo que el modelo transcribió al armar la propuesta.
            transcription = cached_transcription(budget_file.summary, KIND_BUDGET)
            budget = budget_from_transcription(transcription, budget_file.filename) if transcription else None
            if budget is not None:
                chapters, items = _budget_models(tenant_id, project_id, budget)
        elif budget_file is not None:
            budget_data = await self.storage.load(budget_file.storage_key)
            budget = await asyncio.to_thread(read_budget_workbook, budget_data, budget_file.filename)
            if budget is not None:
                chapters, items = _budget_models(tenant_id, project_id, budget)
        if not can_see_amounts(principal):
            # Quien no ve montos recibió la propuesta sin el valor de la UF: se toma del presupuesto
            # (o se mantiene el que había), no se borra.
            parameters_uf = budget.parameters.uf_value if budget is not None else None
            project.uf_value = parameters_uf if parameters_uf is not None else previous_uf_value

        work_items = [
            WorkItem(
                tenant_id=tenant_id,
                project_id=project_id,
                id=item.id.strip(),
                zone_id=None,
                name=item.name.strip(),
                weight_bp=item.weight_bp,
                planned_date=item.planned_date,
                criteria=[],
                edt_code=item.edt_code,
                chapter=item.chapter,
                level=item.level,
                planned_start=item.planned_start,
                declared_pct=item.declared_pct,
                kind=item.kind.value,
                source=item.source,
            )
            for item in request.work_items
        ]

        saved = await self.replace_project_plan_repository.execute(project, work_items, chapters, items)
        return build_project_schema(saved)
