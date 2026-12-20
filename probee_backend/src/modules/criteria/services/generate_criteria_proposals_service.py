from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.core.clients.llm_client import LlmClient
from src.core.clients.storage_client import StorageClient
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.criteria.models.criteria_proposal_model import CriteriaProposal
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.repositories.save_criteria_changes_repository import SaveCriteriaChangesRepository
from src.modules.criteria.services.propose_criteria_with_model_service import ProposeCriteriaWithModelService
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.models.plan_sheet_model import PlanSheet
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.stored_file.models.stored_file_model import StoredFile
from src.shared.constants.criteria_constants import (
    MAX_NOTES_CHARS,
    MODEL_DISCARDED_MESSAGE,
    NO_ASSISTANT_MESSAGE,
    NO_SOURCES_MESSAGE,
    NOT_DXF_LAYER_MESSAGE,
    PROPOSAL_ID_PREFIX,
    UNREADABLE_DRAWING_MESSAGE,
)
from src.shared.constants.plan_sheet_constants import SHEET_NOT_FOUND_MESSAGE
from src.shared.enums.criteria_method_enum import CriteriaMethod
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.criteria.assign_criteria_helper import assign_criteria, criterion_key, drop_repeated
from src.shared.helpers.criteria.build_criteria_proposal_schema_helper import build_criteria_proposal_schema
from src.shared.helpers.criteria.criteria_model_prompt_helper import describe_drawing
from src.shared.helpers.criteria.criterion_draft import CriterionDraft
from src.shared.helpers.criteria.drawing_code_helper import drawing_code
from src.shared.helpers.criteria.extract_pdf_text_helper import extract_pdf_text
from src.shared.helpers.criteria.propose_drawing_criteria_helper import propose_layer_criteria, propose_reference_criteria
from src.shared.helpers.criteria.summarize_drawing_helper import DrawingSummary, summarize_drawing
from src.shared.schemas.criteria_proposal_schemas import GenerateCriteriaResultSchema, GenerateCriteriaSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

# Documentos que pueden ser planos de referencia (unilineal, corte) cuando no son una lámina ni una capa.
REFERENCE_TYPES = {ProjectDocumentType.PLAN.value, ProjectDocumentType.SPECIALTY.value, ProjectDocumentType.OTHER.value}


@dataclass
class _Sources:
    """Lo leído de los planos: criterios por pisos, resúmenes para el modelo y advertencias."""

    by_levels: list[tuple[list[int], list[CriterionDraft]]] = field(default_factory=list)
    drawings: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class GenerateCriteriaProposalsService:
    """Propone criterios de revisión desde las especialidades de una lámina o de todo el proyecto.

    Las reglas leen los DXF (capas de especialidad y planos de referencia) y funcionan sin modelo. Si la
    organización tiene asistente, el modelo propone además desde los planos y la memoria de la ficha.
    Nunca crea partidas ni cambia pesos: solo propone criterios para partidas existentes.
    """

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_plan_sheets_repository: ListPlanSheetsRepository,
        list_sheet_layers_repository: ListSheetLayersRepository,
        list_project_documents_repository: ListProjectDocumentsRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_criteria_proposals_repository: ListCriteriaProposalsRepository,
        save_criteria_changes_repository: SaveCriteriaChangesRepository,
        storage: StorageClient,
        llm_factory: Callable[[], LlmClient | None],
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_plan_sheets_repository = list_plan_sheets_repository
        self.list_sheet_layers_repository = list_sheet_layers_repository
        self.list_project_documents_repository = list_project_documents_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_criteria_proposals_repository = list_criteria_proposals_repository
        self.save_criteria_changes_repository = save_criteria_changes_repository
        self.storage = storage
        self.llm_factory = llm_factory

    async def _summary(self, stored: StoredFile, warnings: list[str]) -> DrawingSummary | None:
        try:
            return summarize_drawing(await self.storage.load(stored.storage_key))
        except ValueError as error:
            warnings.append(UNREADABLE_DRAWING_MESSAGE.format(name=stored.filename, error=error))
            return None

    async def _read_sources(
        self,
        sheets: list[PlanSheet],
        layers: list,
        documents: list[tuple],
    ) -> _Sources:
        sources = _Sources()
        files = {stored.id: stored for _, stored in documents}
        used = {sheet.source_file_id for sheet in sheets} | {layer.source_file_id for layer in layers}
        for sheet in sheets:
            for layer in [layer for layer in layers if layer.sheet_id == sheet.id]:
                stored = files.get(layer.source_file_id)
                if stored is None or stored.kind != FileKind.DXF.value:
                    sources.warnings.append(NOT_DXF_LAYER_MESSAGE.format(name=layer.name))
                    continue
                summary = await self._summary(stored, sources.warnings)
                if summary is None:
                    continue
                code = drawing_code(stored.filename, layer.name)
                sources.by_levels.append((list(sheet.levels or []), propose_layer_criteria(code, summary)))
                sources.drawings.append(describe_drawing(f"{code} ({layer.discipline}, pisos {sheet.levels or 'sin piso'})", summary))

        levels = sorted({level for sheet in sheets for level in sheet.levels or []})
        for document, stored in documents:
            if document.doc_type not in REFERENCE_TYPES or stored.kind != FileKind.DXF.value or stored.id in used:
                continue
            summary = await self._summary(stored, sources.warnings)
            if summary is None:
                continue
            code = drawing_code(stored.filename, stored.filename)
            drafts = propose_reference_criteria(code, summary)
            if drafts:
                sources.by_levels.append((levels, drafts))
                sources.drawings.append(describe_drawing(f"{code} (referencia)", summary))
        return sources

    async def _notes(self, documents: list[tuple]) -> str | None:
        for document, stored in documents:
            if document.doc_type == ProjectDocumentType.DATA_SHEET.value and stored.kind == FileKind.PDF.value:
                return extract_pdf_text(await self.storage.load(stored.storage_key), MAX_NOTES_CHARS) or None
        return None

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        request: GenerateCriteriaSchema,
        now: datetime,
    ) -> GenerateCriteriaResultSchema:
        await self.find_editable_project_service.execute(principal.tenant_id, project_id)
        sheets = await self.list_plan_sheets_repository.execute(principal.tenant_id, project_id)
        if request.sheet_id is not None:
            sheets = [sheet for sheet in sheets if sheet.id == request.sheet_id]
            if not sheets:
                raise NotFoundException(SHEET_NOT_FOUND_MESSAGE)
        layers = await self.list_sheet_layers_repository.execute(principal.tenant_id, project_id)
        documents = await self.list_project_documents_repository.execute(principal.tenant_id, project_id)
        sources = await self._read_sources(sheets, layers, documents)
        if not sources.drawings and not any(layer.sheet_id in {sheet.id for sheet in sheets} for layer in layers):
            raise BadRequestException(NO_SOURCES_MESSAGE)

        work_items = await self.list_work_items_repository.execute(principal.tenant_id, project_id)
        existing = await self.list_criteria_proposals_repository.execute(principal.tenant_id, project_id)
        taken = {(proposal.work_item_id, criterion_key(proposal.text)) for proposal, _ in existing}

        pairs = [pair for levels, drafts in sources.by_levels for pair in assign_criteria(drafts, work_items, levels)]
        warnings = list(sources.warnings)
        used_model = False
        model_drafts: list[CriterionDraft] = []
        if request.use_model:
            llm = self.llm_factory()
            if llm is None:
                warnings.append(NO_ASSISTANT_MESSAGE)
            else:
                sheet_levels = sorted({level for sheet in sheets for level in sheet.levels or []})
                scope = [
                    item
                    for item in work_items
                    if item.kind == WorkItemKind.PAYMENT.value and (item.level in sheet_levels if sheet_levels else True)
                ]
                listed = [
                    {"id": item.id, "edt": item.edt_code, "name": item.name, "level": item.level, "criteria": item.criteria}
                    for item in scope
                ]
                model_drafts, warning = await ProposeCriteriaWithModelService(llm).execute(
                    sources.drawings, listed, await self._notes(documents)
                )
                used_model = warning is None
                if warning:
                    warnings.append(warning)
                model_pairs = assign_criteria(model_drafts, scope, [])
                pairs += model_pairs
                discarded = len(model_drafts) - len(model_pairs)
                if discarded:
                    warnings.append(MODEL_DISCARDED_MESSAGE.format(count=discarded))

        kept, repeated = drop_repeated(pairs, taken)
        sheet_by_level = {level: sheet.id for sheet in sheets for level in sheet.levels or []}
        proposals = [
            CriteriaProposal(
                tenant_id=principal.tenant_id,
                project_id=project_id,
                id=f"{PROPOSAL_ID_PREFIX}{uuid4().hex[:10]}",
                work_item_id=item.id,
                level=item.level,
                sheet_id=sheet_by_level.get(item.level) if item.level is not None else (sheets[0].id if len(sheets) == 1 else None),
                text=draft.text,
                discipline=draft.discipline.value,
                source_kind=draft.source_kind.value,
                source_ref=draft.source_ref,
                method=draft.method.value,
                status=CriteriaProposalStatus.PROPOSED.value,
                position=position,
                created_at=now,
                created_by=principal.name,
            )
            for position, (item, draft) in enumerate(kept)
        ]
        if proposals:
            await self.save_criteria_changes_repository.execute(proposals)
        items_by_id = {item.id: item for item in work_items}
        by_model = sum(1 for proposal in proposals if proposal.method == CriteriaMethod.MODEL.value)
        return GenerateCriteriaResultSchema(
            created=len(proposals),
            by_rules=len(proposals) - by_model,
            by_model=by_model,
            repeated=repeated,
            used_model=used_model,
            warnings=warnings,
            proposals=[build_criteria_proposal_schema(proposal, items_by_id[proposal.work_item_id]) for proposal in proposals],
        )
