import asyncio
from collections.abc import Awaitable, Callable

from src.core.clients.llm_client import LlmClient
from src.core.clients.storage_client import StorageClient
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.project_import.services.extract_project_sheet_service import ExtractProjectSheetService
from src.modules.project_import.services.transcribe_pdf_service import TranscribePdfService
from src.modules.stored_file.models.stored_file_model import StoredFile
from src.modules.stored_file.repositories.save_stored_file_repository import SaveStoredFileRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.constants.project_import_constants import PDF_LABELS, PDF_LLM_DISABLED_MESSAGE, SHEET_LLM_DISABLED_MESSAGE
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.cached_transcription_helper import PDF_TRANSCRIPTION_KEY, cached_transcription
from src.shared.helpers.imports.build_import_proposal_helper import ORIGIN_BUDGET, ORIGIN_GANTT, ORIGIN_SHEET, build_import_proposal
from src.shared.helpers.imports.pdf_transcription_prompt_helper import KIND_BUDGET, KIND_GANTT
from src.shared.helpers.imports.pick_latest_documents_helper import pick_latest_documents
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook
from src.shared.helpers.imports.read_pdf_transcription_helper import budget_from_transcription, gantt_from_transcription
from src.shared.schemas.import_proposal_schemas import (
    ImportProposalSchema,
    ProposalDocumentSchema,
    ProposalWarningSchema,
)
from src.shared.schemas.pdf_transcription_schemas import PdfTranscriptionSchema
from src.shared.schemas.project_sheet_schema import ProjectSheetSchema

# La ficha leída por el modelo se guarda en el resumen del archivo para no volver a pagarla.
SHEET_SUMMARY_KEY = "projectSheet"
PDF_ORIGINS = {KIND_BUDGET: ORIGIN_BUDGET, KIND_GANTT: ORIGIN_GANTT}
UsageRecorder = Callable[[dict], Awaitable[None]]


class BuildImportProposalService:
    """Arma la propuesta con el documento más nuevo de cada tipo: ficha, presupuesto y Gantt."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_project_documents_repository: ListProjectDocumentsRepository,
        save_stored_file_repository: SaveStoredFileRepository,
        storage: StorageClient,
        llm_factory: Callable[[], LlmClient | None],
        usage_recorder: UsageRecorder | None = None,
    ):
        self.find_project_repository = find_project_repository
        self.list_project_documents_repository = list_project_documents_repository
        self.save_stored_file_repository = save_stored_file_repository
        self.storage = storage
        # Sin modelo listo en la organización, la fábrica devuelve None.
        self.llm_factory = llm_factory
        # Deja en la actividad los tokens que costó transcribir los PDF.
        self.usage_recorder = usage_recorder
        self.usage = {"calls": 0, "inputTokens": 0, "outputTokens": 0}

    async def execute(self, tenant_id: str, project_id: str) -> ImportProposalSchema:
        project = await self.find_project_repository.execute(tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        rows = await self.list_project_documents_repository.execute(tenant_id, project_id)
        latest = pick_latest_documents([(document.doc_type, stored_file) for document, stored_file in rows])
        warnings: list[ProposalWarningSchema] = []

        budget_file = latest.get(ProjectDocumentType.BUDGET)
        gantt_file = latest.get(ProjectDocumentType.GANTT)
        sheet_file = latest.get(ProjectDocumentType.DATA_SHEET)

        budget = None
        if budget_file is not None and budget_file.kind == FileKind.PDF.value:
            transcription = await self._transcribe(budget_file, KIND_BUDGET, warnings)
            budget = budget_from_transcription(transcription, budget_file.filename) if transcription else None
        elif budget_file is not None:
            data = await self.storage.load(budget_file.storage_key)
            budget = await asyncio.to_thread(read_budget_workbook, data, budget_file.filename)
            if budget is None:
                warnings.append(ProposalWarningSchema(
                    origin="presupuesto",
                    message=f"«{budget_file.filename}» no parece un presupuesto: no encontré Ítem, Descripción y Total.",
                ))

        gantt = None
        if gantt_file is not None and gantt_file.kind == FileKind.PDF.value:
            transcription = await self._transcribe(gantt_file, KIND_GANTT, warnings)
            gantt = gantt_from_transcription(transcription, gantt_file.filename) if transcription else None
        elif gantt_file is not None:
            data = await self.storage.load(gantt_file.storage_key)
            gantt = await asyncio.to_thread(read_gantt_workbook, data, gantt_file.filename)
            if gantt is None:
                warnings.append(ProposalWarningSchema(
                    origin="gantt",
                    message=f"«{gantt_file.filename}» no parece una Gantt: no encontré EDT, Actividad, Inicio y Fin.",
                ))

        sheet = await self._read_sheet(sheet_file, warnings) if sheet_file is not None else None
        if self.usage_recorder is not None and self.usage["calls"]:
            await self.usage_recorder(self.usage)

        parts = build_import_proposal(sheet, budget, gantt, sheet_file.filename if sheet_file else None)
        if not parts.project.name:
            parts.project.name = project.name

        return ImportProposalSchema(
            project=parts.project,
            sources=parts.sources,
            model_fields=parts.model_fields,
            budget=parts.budget,
            work_items=parts.work_items,
            warnings=[*warnings, *parts.warnings],
            documents=[
                ProposalDocumentSchema(file_id=stored_file.id, filename=stored_file.filename, doc_type=document.doc_type)
                for document, stored_file in rows
            ],
            weight_sum_bp=sum(item.weight_bp for item in parts.work_items),
            payment_item_count=sum(1 for item in parts.work_items if item.kind == WorkItemKind.PAYMENT),
            control_item_count=sum(1 for item in parts.work_items if item.kind == WorkItemKind.CONTROL),
        )

    async def _transcribe(
        self, stored_file: StoredFile, kind: str, warnings: list[ProposalWarningSchema]
    ) -> PdfTranscriptionSchema | None:
        """El modelo transcribe el PDF una vez; después se usa lo guardado en el resumen del archivo."""
        cached = cached_transcription(stored_file.summary, kind)
        if cached is not None:
            return cached

        llm = self.llm_factory()
        if llm is None:
            label = PDF_LABELS[kind]
            warnings.append(ProposalWarningSchema(origin=PDF_ORIGINS[kind], message=PDF_LLM_DISABLED_MESSAGE.format(label=label)))
            return None

        data = await self.storage.load(stored_file.storage_key)
        service = TranscribePdfService(llm)
        transcription, warning = await service.execute(data, kind)
        for key, value in service.usage.items():
            self.usage[key] += value
        if warning:
            warnings.append(ProposalWarningSchema(origin=PDF_ORIGINS[kind], message=warning))
        if transcription is not None:
            stored_file.summary = {
                **(stored_file.summary or {}),
                PDF_TRANSCRIPTION_KEY: transcription.model_dump(mode="json", by_alias=True),
            }
            await self.save_stored_file_repository.execute(stored_file)
        return transcription

    async def _read_sheet(self, stored_file: StoredFile, warnings: list[ProposalWarningSchema]) -> ProjectSheetSchema | None:
        cached = (stored_file.summary or {}).get(SHEET_SUMMARY_KEY)
        if cached:
            return ProjectSheetSchema.model_validate(cached)

        if stored_file.kind != FileKind.PDF.value:
            warnings.append(ProposalWarningSchema(origin=ORIGIN_SHEET, message="La ficha debe ser un PDF para leerla."))
            return None

        llm = self.llm_factory()
        if llm is None:
            warnings.append(ProposalWarningSchema(origin=ORIGIN_SHEET, message=SHEET_LLM_DISABLED_MESSAGE))
            return None

        data = await self.storage.load(stored_file.storage_key)
        sheet, warning = await ExtractProjectSheetService(llm).execute(data)
        if warning:
            warnings.append(ProposalWarningSchema(origin=ORIGIN_SHEET, message=warning))
        if sheet is not None:
            stored_file.summary = {**(stored_file.summary or {}), SHEET_SUMMARY_KEY: sheet.model_dump(mode="json", by_alias=True)}
            await self.save_stored_file_repository.execute(stored_file)
        return sheet
