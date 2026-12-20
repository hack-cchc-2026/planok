"""Herramientas que el asistente y los agentes MCP usan para operar Probee.

Cada herramienta declara los permisos de módulo que exige y si escribe datos. Solo se ofrecen las que
el usuario puede usar, y se vuelve a comprobar el permiso al ejecutarlas. Las reglas de negocio viven
en los servicios: las herramientas solo los llaman, así un modelo nunca decide un resultado.
"""

import base64
import binascii
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.remote_file_client import RemoteFileError, download_remote_file
from src.core.clients.storage_client import StorageClient
from src.modules.capture.services.capture_service import CAPTURE_LINK_MINUTES, CaptureService, capture_url
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.activity.repositories.list_activity_repository import ListActivityRepository
from src.modules.activity.services.list_activity_service import ListActivityService
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.evidence.repositories.save_evidence_repository import SaveEvidenceRepository
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.evidence.services.create_evidence_from_files_service import (
    PHOTO_KINDS,
    CreateEvidenceFromFilesService,
)
from src.modules.evidence.services.list_evidences_service import ListEvidencesService
from src.modules.evidence.repositories.update_evidence_details_repository import (
    UpdateEvidenceDetailsRepository,
)
from src.modules.evidence.repositories.add_evidence_media_repository import AddEvidenceMediaRepository
from src.modules.evidence.services.attach_evidence_media_service import (
    AttachEvidenceMediaService,
    MediaAttachment,
)
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.modules.evidence.services.update_evidence_service import UpdateEvidenceService
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.payment.repositories.find_payment_statement_repository import FindPaymentStatementRepository
from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.payment.services.find_payment_project_service import FindPaymentProjectService
from src.modules.payment.services.get_payment_statement_service import GetPaymentStatementService
from src.modules.payment.services.list_payment_statements_service import ListPaymentStatementsService
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.services.list_criteria_proposals_service import ListCriteriaProposalsService
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.modules.payment.repositories.list_budget_chapters_repository import ListBudgetChaptersRepository
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.calculate_payment_statement_service import CalculatePaymentStatementService
from src.modules.payment.services.create_payment_statement_service import CreatePaymentStatementService
from src.modules.payment.services.payment_statement_context import LoadPaymentStatementService
from src.modules.payment.services.recalculate_payment_statement_service import RecalculatePaymentStatementService
from src.modules.payment.services.review_payment_statement_service import ReviewPaymentStatementService
from src.modules.payment.services.submit_payment_statement_service import SubmitPaymentStatementService
from src.modules.payment.services.update_declared_progress_service import UpdateDeclaredProgressService
from src.shared.schemas.payment_statement_schemas import (
    CreatePaymentStatementSchema,
    PaymentStatementSchema,
    UpdateDeclaredProgressSchema,
)
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.modules.project.services.create_project_service import CreateProjectService
from src.modules.project.services.get_project_overview_service import GetProjectOverviewService
from src.shared.helpers.project.hide_contract_amounts_helper import can_see_amounts
from src.modules.project.services.resolve_default_project_service import ResolveDefaultProjectService
from src.shared.helpers.project.filter_visible_projects_helper import filter_visible_projects
from src.modules.report.services.get_report_service import GetReportService
from src.modules.stored_file.repositories.find_stored_file_repository import (
    FindStoredFileRepository,
)
from src.modules.stored_file.repositories.list_stored_files_repository import (
    ListStoredFilesRepository,
)
from src.modules.stored_file.repositories.save_stored_file_repository import (
    SaveStoredFileRepository,
)
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.list_tenant_users_repository import (
    ListTenantUsersRepository,
)
from src.modules.tenant_user.repositories.replace_tenant_user_permissions_repository import (
    ReplaceTenantUserPermissionsRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import SaveTenantUserRepository
from src.modules.tenant_user.services.list_tenant_users_service import ListTenantUsersService
from src.modules.tenant_user.services.update_tenant_user_service import UpdateTenantUserService
from src.modules.tenant_user.services.replace_tenant_user_permissions_service import (
    ReplaceTenantUserPermissionsService,
)
from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH, MAX_PHOTOS_PER_EVIDENCE
from src.shared.constants.file_constants import (
    DOCUMENT_KINDS,
    MAX_AUDIO_BYTES,
    MAX_DOCUMENT_BYTES,
    MAX_MEDIA_PER_EVIDENCE,
    MAX_PHOTO_BYTES,
    MAX_VIDEO_BYTES,
    MEDIA_KINDS,
    UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
    UNSUPPORTED_MEDIA_MESSAGE,
    UNSUPPORTED_PHOTO_MESSAGE,
    VIDEO_KINDS,
)
from src.shared.constants.permission_group_constants import (
    DASHBOARD_VIEW_PERMISSIONS,
    PROJECT_VIEW_PERMISSIONS,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.result_enum import Result
from src.shared.helpers.files.build_stored_file_schema_helper import build_stored_file_schema
from src.shared.helpers.files.detect_file_kind_helper import detect_file_kind
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.pick_default_project_helper import pick_default_project
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.schemas.evidence_command_schemas import CreateEvidenceInputSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.constants.project_constants import MAX_PROJECT_ADDRESS_LENGTH, MAX_PROJECT_NAME_LENGTH
from src.shared.schemas.project_command_schemas import CreateProjectSchema
from src.shared.schemas.tenant_user_schemas import UpdateTenantUserRequestSchema

PermissionRequirement = tuple[Module, PermissionAction]


class ToolError(Exception):
    """Error que se devuelve al modelo como resultado de la herramienta (no rompe la conversación)."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


@dataclass
class ToolContext:
    session: AsyncSession
    principal: TenantPrincipalSchema
    storage: StorageClient
    now: datetime
    channel: str = "mcp"


OPENAI_FILE_SCHEMA = {
    "type": "object",
    "properties": {
        "download_url": {"type": "string"},
        "file_id": {"type": "string"},
        "mime_type": {"type": "string"},
        "file_name": {"type": "string"},
    },
    "required": ["download_url", "file_id"],
    "additionalProperties": False,
}


@dataclass
class ToolDefinition:
    name: str
    title: str
    description: str
    input_model: type[BaseModel]
    handler: Callable[[ToolContext, BaseModel], Awaitable[dict]]
    any_of: tuple[PermissionRequirement, ...] = ()
    is_write: bool = False
    module: str | None = None
    annotations: dict = field(default_factory=dict)
    # Metadatos extra del descriptor MCP (por ejemplo, openai/fileParams para que ChatGPT entregue archivos).
    meta: dict = field(default_factory=dict)
    # No basta tener el permiso en un proyecto: crear un proyecto es de la organización.
    organization_only: bool = False

    def is_allowed_for(self, principal: TenantPrincipalSchema) -> bool:
        return not self.any_of or any(principal.has_permission(module, action) for module, action in self.any_of)

    def is_offered_to(self, principal: TenantPrincipalSchema) -> bool:
        """Se ofrece si el usuario la puede usar en la organización o en alguno de sus proyectos. Las de la
        organización (crear un proyecto) piden el permiso de la organización, como en la web."""
        if self.organization_only:
            return self.is_allowed_for(principal)
        return not self.any_of or any(
            principal.has_permission_in_some_project(module, action) for module, action in self.any_of
        )

    @property
    def takes_project(self) -> bool:
        return "project_id" in self.input_model.model_fields

    def input_schema(self) -> dict:
        schema = self.input_model.model_json_schema(by_alias=True)
        schema.pop("title", None)
        file_params = self.meta.get("openai/fileParams") or []
        if file_params:
            # ChatGPT exige el esquema exacto del objeto archivo (sin "o nulo") para entregar adjuntos.
            definitions = schema.setdefault("$defs", {})
            definitions.pop("OpenAIFileInput", None)
            definitions["OpenAIFile"] = OPENAI_FILE_SCHEMA
            for name in file_params:
                description = schema["properties"].get(name, {}).get("description")
                schema["properties"][name] = {"$ref": "#/$defs/OpenAIFile", **({"description": description} if description else {})}
        return schema


# ---------- entradas ----------


class NoInput(BaseModel):
    pass


class ProjectInput(BaseModel):
    project_id: str | None = Field(
        default=None,
        alias="projectId",
        min_length=1,
        max_length=50,
        description="Id del proyecto (ver list_projects). Si falta, se usa el primer proyecto activo.",
    )


class ListEvidencesInput(ProjectInput):
    status: EvidenceStatus | None = Field(default=None, description="pendiente, verificada o rechazada")
    work_item_id: str | None = Field(default=None, alias="workItemId", description="Id de la partida, por ejemplo P04")


class EvidenceIdInput(ProjectInput):
    evidence_id: str = Field(alias="evidenceId", min_length=1, max_length=50, description="Id de la evidencia, por ejemplo E3")


class PhotoToolInput(BaseModel):
    file_id: str | None = Field(default=None, alias="fileId", description="Id de una foto adjunta en la conversación")
    data_base64: str | None = Field(default=None, alias="dataBase64", description="Foto JPG, PNG o WEBP en base64 (agentes MCP)")
    filename: str | None = Field(default=None, max_length=120)
    # Sin lat, lon ni fecha: la ubicación y la hora salen solo de los metadatos del archivo (EXIF),
    # para que ni el agente ni la persona puedan escribirlas. Si el agente las envía, se ignoran.


class MediaToolInput(BaseModel):
    file_id: str | None = Field(default=None, alias="fileId", description="Id devuelto por upload_media para un video o audio")
    data_base64: str | None = Field(default=None, alias="dataBase64", description="Video (MP4, MOV, WEBM) o audio (M4A, MP3, WAV, OGG) en base64")
    filename: str | None = Field(default=None, max_length=120)


class OpenAIFileInput(BaseModel):
    """Archivo que ChatGPT entrega con openai/fileParams: un enlace temporal para descargarlo."""

    model_config = ConfigDict(extra="ignore")

    download_url: str = Field(max_length=4000)
    file_id: str = Field(max_length=300)
    mime_type: str | None = None
    file_name: str | None = None


class RequestCaptureLinkToolInput(ProjectInput):
    work_item_id: str = Field(alias="workItemId", min_length=1, max_length=50, description="Partida, por ejemplo P11")
    result: Result = Field(description="cumple, observado o no_ejecutado")
    criteria_met: list[str] = Field(default_factory=list, alias="criteriaMet", max_length=10, description="Criterios de la partida que se cumplen, con el texto exacto")
    comment: str = Field(default="", max_length=MAX_COMMENT_LENGTH)
    progress_pct: float | None = Field(default=None, alias="progressPct", ge=0, le=100, description="Solo en proyectos pagados por avance parcial: % de la partida que se ve ejecutado")
    media_file_ids: list[str] = Field(default_factory=list, alias="mediaFileIds", max_length=MAX_MEDIA_PER_EVIDENCE, description="fileId de videos o audios ya subidos con upload_media, para incluirlos en la evidencia")


class CreateProjectToolInput(BaseModel):
    name: str = Field(min_length=1, max_length=MAX_PROJECT_NAME_LENGTH, description="Nombre del proyecto u obra")
    address: str | None = Field(default=None, max_length=MAX_PROJECT_ADDRESS_LENGTH, description="Dirección de la obra con calle, número y comuna. Con ella se ubica la obra (geocerca) y es necesaria para activarla")
    start_date: date | None = Field(default=None, alias="startDate", description="Inicio planificado, AAAA-MM-DD (opcional)")
    end_date: date | None = Field(default=None, alias="endDate", description="Término planificado, AAAA-MM-DD (opcional)")


class CaptureIdInput(BaseModel):
    capture_id: str = Field(alias="captureId", min_length=1, max_length=36)


class UploadMediaToolInput(BaseModel):
    file: OpenAIFileInput | None = Field(default=None, description="Archivo adjunto en el chat (ChatGPT lo completa solo). Úsalo siempre que el archivo esté adjunto")
    data_base64: str | None = Field(default=None, alias="dataBase64", description="Solo si no puedes pasar el archivo en file: foto (JPG, PNG, WEBP), video (MP4, MOV, WEBM) o audio (M4A, MP3, WAV, OGG) en base64")
    filename: str | None = Field(default=None, max_length=120)
    description: str = Field(default="", max_length=300)


class AttachEvidenceMediaToolInput(ProjectInput):
    evidence_id: str = Field(alias="evidenceId", min_length=1, max_length=50)
    media: list[MediaToolInput] = Field(min_length=1, max_length=MAX_MEDIA_PER_EVIDENCE)


class CreateEvidenceToolInput(ProjectInput):
    work_item_id: str = Field(alias="workItemId", min_length=1, max_length=50)
    result: Result = Field(description="cumple, observado o no_ejecutado")
    criteria_met: list[str] = Field(default_factory=list, alias="criteriaMet", max_length=10, description="Criterios de la partida que se cumplen, con el texto exacto")
    comment: str = Field(default="", max_length=MAX_COMMENT_LENGTH)
    photos: list[PhotoToolInput] = Field(default_factory=list, max_length=MAX_PHOTOS_PER_EVIDENCE, description="1 a 3 fotos con fileId de upload_media. Sin fotos, se crea un enlace de captura para que la persona las tome con su teléfono")
    media: list[MediaToolInput] = Field(default_factory=list, max_length=MAX_MEDIA_PER_EVIDENCE, description="Videos o audios opcionales que respaldan la evidencia")
    progress_pct: float | None = Field(default=None, alias="progressPct", ge=0, le=100, description="Solo si el proyecto paga por avance parcial (opcional): % de la partida que se ve ejecutado, de 0 a 100. Si falta y cumple, vale 100")


class UpdateEvidenceToolInput(ProjectInput):
    evidence_id: str = Field(alias="evidenceId", min_length=1, max_length=50)
    result: Result | None = Field(default=None, description="Nuevo resultado: cumple, observado o no_ejecutado")
    criteria_met: list[str] | None = Field(default=None, alias="criteriaMet", max_length=10, description="Lista completa de criterios que se cumplen, con el texto exacto")
    comment: str | None = Field(default=None, max_length=MAX_COMMENT_LENGTH, description="Nuevo comentario (reemplaza al anterior)")


class UpdateUserToolInput(BaseModel):
    user_id: str = Field(alias="userId", min_length=1, max_length=36)
    name: str | None = Field(default=None, min_length=1, max_length=80)
    is_active: bool | None = Field(default=None, alias="isActive", description="false desactiva al usuario; true lo reactiva")


class ReviewEvidenceToolInput(ProjectInput):
    evidence_id: str = Field(alias="evidenceId", min_length=1, max_length=50)
    decision: str = Field(pattern="^(confirmar|rechazar)$", description="confirmar o rechazar")
    rejection_reason: str | None = Field(default=None, alias="rejectionReason", max_length=500, description="Obligatorio al rechazar")
    progress_pct: float | None = Field(default=None, alias="progressPct", ge=0, le=100, description="Opcional al confirmar, solo si el proyecto paga por avance parcial: % de la partida que se ve ejecutado")
    result: str | None = Field(default=None, pattern="^(cumple|observado|no_ejecutado)$", description="Opcional y solo al confirmar: resultado final de la partida si no coincide con el que declaró el auditor (por ejemplo cumple, para cerrar una observación sin una auditoría nueva). Queda registrado lo que declaró el auditor")


class PaymentStatementInput(ProjectInput):
    number: int = Field(ge=1, description="Número del estado de pago en el proyecto (1, 2, 3…)")


class CriteriaProposalsInput(ProjectInput):
    level: int | None = Field(default=None, description="Piso (negativo en subterráneos)")
    discipline: CriterionDiscipline | None = Field(default=None, description="electrica, sanitaria, estructura, arquitectura u otra")
    status: CriteriaProposalStatus | None = Field(default=None, description="propuesto, aceptado o descartado")


class PreparePaymentStatementInput(ProjectInput):
    cutoff_date: date | None = Field(
        default=None,
        alias="cutoffDate",
        description="Fecha de corte (AAAA-MM-DD). Si falta, se usa la fecha de trabajo del proyecto.",
    )


class UpdateDeclaredProgressInput(PaymentStatementInput):
    work_item_id: str = Field(alias="workItemId", min_length=1, max_length=50, description="Id de la partida (ver get_payment_statement)")
    declared_pct: float = Field(alias="declaredPct", ge=0, le=100, description="Avance declarado por la constructora, de 0 a 100")


class ObservePaymentStatementInput(PaymentStatementInput):
    comment: str = Field(min_length=1, max_length=1000, description="Qué debe corregir la constructora")


class DocumentIdInput(BaseModel):
    document_id: str = Field(alias="documentId", min_length=1, max_length=36)


class UploadDocumentToolInput(BaseModel):
    file_id: str | None = Field(default=None, alias="fileId", description="Id de un archivo adjunto en la conversación")
    data_base64: str | None = Field(default=None, alias="dataBase64", description="Archivo en base64 (agentes MCP)")
    filename: str | None = Field(default=None, max_length=120)
    description: str = Field(default="", max_length=300)


class UpdateUserPermissionsToolInput(BaseModel):
    user_id: str = Field(alias="userId", min_length=1, max_length=36)
    permissions: dict[str, list[str]] = Field(description='Permisos completos, por ejemplo {"plan": ["read"], "review": ["read", "approve"]}')


class ListActivityToolInput(BaseModel):
    user_id: str | None = Field(default=None, alias="userId", description="Solo si tienes permiso para ver usuarios")
    limit: int = Field(default=20, ge=1, le=100)


# ---------- ayudas ----------


def _decode_base64(data: str) -> bytes:
    """Acepta base64 estándar o URL-safe, con o sin prefijo data:...;base64, saltos de línea o relleno."""
    text = data.strip()
    if text.startswith("data:") and "," in text:
        text = text.split(",", 1)[1]
    text = "".join(text.split()).replace("-", "+").replace("_", "/")
    text += "=" * (-len(text) % 4)
    try:
        decoded = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ToolError(
            "El archivo en base64 no es válido. Envía el contenido completo del archivo codificado en base64 en dataBase64"
        ) from error
    if not decoded:
        raise ToolError("El archivo en base64 está vacío")
    return decoded


async def _file_id_from_input(
    context: ToolContext,
    file_id: str | None,
    data_base64: str | None,
    filename: str | None,
    category: FileCategory,
    allowed_kinds,
    max_bytes: int,
    description: str = "",
    unsupported_message: str | None = None,
) -> str:
    if file_id:
        stored_file = await FindStoredFileRepository(context.session).execute(context.principal.tenant_id, file_id)
        if stored_file is None:
            raise ToolError(
                f"No se encontró el archivo {file_id}. fileId debe ser el que devuelve upload_media; "
                "los identificadores de adjuntos del chat no sirven. Sube el archivo con upload_media (dataBase64) y usa su fileId"
            )
        return stored_file.id
    if not data_base64:
        raise ToolError("Indica fileId o dataBase64")

    extra = {"unsupported_message": unsupported_message} if unsupported_message else {}
    stored_file = await StoreFileService(SaveStoredFileRepository(context.session), context.storage).execute(
        context.principal,
        category,
        _decode_base64(data_base64),
        filename,
        description,
        allowed_kinds,
        max_bytes,
        context.now,
        **extra,
    )
    return stored_file.id


async def _media_attachment(context: ToolContext, media: MediaToolInput) -> MediaAttachment:
    file_id = await _media_file_id(context, media)
    return MediaAttachment(file_id=file_id)


async def _media_file_id(context: ToolContext, media: MediaToolInput) -> str:
    """Guarda (o valida) un video o audio de evidencia y devuelve el id del archivo."""
    if media.file_id:
        stored_file = await FindStoredFileRepository(context.session).execute(context.principal.tenant_id, media.file_id)
        if (
            stored_file is None
            or stored_file.category != FileCategory.EVIDENCE_MEDIA.value
            or FileKind(stored_file.kind) not in MEDIA_KINDS
        ):
            raise ToolError(
                f"No se encontró el video o audio {media.file_id}. fileId debe ser el que devuelve upload_media; "
                "los identificadores de adjuntos del chat no sirven. Súbelo antes con upload_media (dataBase64)"
            )
        return stored_file.id
    if not media.data_base64:
        raise ToolError("Indica fileId o dataBase64 en cada video o audio")
    data = _decode_base64(media.data_base64)
    kind = detect_file_kind(data)
    if kind not in MEDIA_KINDS:
        raise ToolError(UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE)
    return await _file_id_from_input(
        context,
        None,
        media.data_base64,
        media.filename,
        FileCategory.EVIDENCE_MEDIA,
        MEDIA_KINDS,
        MAX_VIDEO_BYTES if kind in VIDEO_KINDS else MAX_AUDIO_BYTES,
        unsupported_message=UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
    )


def _dump(model: BaseModel) -> dict:
    return model.model_dump(mode="json", by_alias=True)


async def _resolve_project(context: ToolContext, args: BaseModel) -> tuple[Project, dict]:
    """Proyecto de la herramienta y los datos que lo identifican en la respuesta.

    Sin projectId se usa el primer proyecto activo y la respuesta lo dice, para que el modelo no
    hable de otro proyecto sin saberlo.
    """
    tenant_id = context.principal.tenant_id
    project_id = getattr(args, "project_id", None)

    if project_id:
        project = await FindProjectRepository(context.session).execute(tenant_id, project_id)
        if project is None or not context.principal.can_see_project(project_id):
            raise ToolError(f"{PROJECT_NOT_FOUND_MESSAGE}: {project_id}")
        return project, {"project": {"id": project.id, "name": project.name}}

    project = await resolve_default_tool_project(context)
    return project, {
        "project": {"id": project.id, "name": project.name},
        "projectNote": (
            f"No se indicó projectId: se usó el primer proyecto activo, «{project.name}» ({project.id})."
        ),
    }


async def resolve_default_tool_project(context: ToolContext) -> Project:
    """Primer proyecto activo entre los que el usuario puede abrir."""
    return await ResolveDefaultProjectService(ListProjectsRepository(context.session)).execute(
        context.principal.tenant_id, context.principal.visible_project_ids()
    )


# ---------- manejadores ----------


async def create_project(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, CreateProjectToolInput)
    project = await CreateProjectService(SaveProjectRepository(context.session)).execute(
        context.principal,
        CreateProjectSchema(name=args.name, address=args.address, start_date=args.start_date, end_date=args.end_date),
        context.now,
    )
    return {
        "project": {
            "id": project.id,
            "name": project.name,
            "status": project.status.value,
            "address": project.address,
            "startDate": project.start_date.isoformat() if project.start_date else None,
            "endDate": project.end_date.isoformat() if project.end_date else None,
            "located": project.has_geofence,
            "locatedAt": project.geofence_label,
        },
        "note": (
            "El proyecto quedó en borrador. "
            + (
                f"La obra quedó ubicada según su dirección ({project.geofence_label}); confirma con la persona que sea el lugar correcto. "
                if project.has_geofence
                else "La obra no quedó ubicada: falta la dirección o no se encontró. Pide a la persona la dirección con calle, número y comuna y corrígela en el portal; sin ubicar no se puede activar. "
            )
            + "Para usarlo falta, en el portal (Proyectos): cargar las partidas (importando el presupuesto y la "
            "carta Gantt) y activarlo; activarlo requiere permiso para aprobar el plan. Mientras esté en borrador "
            "no acepta evidencias. Usa este projectId en las demás herramientas."
        ),
    }


async def list_projects(context: ToolContext, _: BaseModel) -> dict:
    projects = filter_visible_projects(
        await ListProjectsRepository(context.session).execute(context.principal.tenant_id),
        context.principal.visible_project_ids(),
    )
    default_project = pick_default_project(projects)
    return {
        "projects": [
            {
                "id": project.id,
                "name": project.name,
                "status": project.status,
                "cutoffDate": project.cutoff_date.isoformat() if project.cutoff_date else None,
                "today": resolve_project_today(build_project_schema(project), context.now).isoformat(),
                "isDefault": default_project is not None and project.id == default_project.id,
            }
            for project in projects
        ]
    }


async def get_project_overview(context: ToolContext, args: BaseModel) -> dict:
    tenant_id = context.principal.tenant_id
    project, project_info = await _resolve_project(context, args)
    overview = await GetProjectOverviewService(
        FindProjectRepository(context.session),
        ListZonesRepository(context.session),
        ListWorkItemsRepository(context.session),
    ).execute(tenant_id, project.id, context.now, show_amounts=can_see_amounts(context.principal))
    dashboard = await GetDashboardService(
        FindProjectRepository(context.session),
        ListWorkItemsRepository(context.session),
        ListEvidencesRepository(context.session),
    ).execute(tenant_id, project.id, context.now)
    data = {**project_info, **_dump(overview)}
    for work_item in data["workItems"]:
        work_item["status"] = dashboard.statuses.get(work_item["id"])
        work_item["statusNotes"] = dashboard.status_notes.get(work_item["id"], [])
    for zone in data["zones"]:
        zone.pop("floorPlan", None)
    return data


async def get_dashboard(context: ToolContext, args: BaseModel) -> dict:
    project, project_info = await _resolve_project(context, args)
    dashboard = await GetDashboardService(
        FindProjectRepository(context.session),
        ListWorkItemsRepository(context.session),
        ListEvidencesRepository(context.session),
    ).execute(context.principal.tenant_id, project.id, context.now)
    data = {**project_info, **_dump(dashboard)}
    data.pop("curve", None)
    return data


async def get_report(context: ToolContext, args: BaseModel) -> dict:
    project, project_info = await _resolve_project(context, args)
    find_project_repository = FindProjectRepository(context.session)
    list_work_items_repository = ListWorkItemsRepository(context.session)
    list_evidences_repository = ListEvidencesRepository(context.session)
    report = await GetReportService(
        GetDashboardService(find_project_repository, list_work_items_repository, list_evidences_repository),
        find_project_repository,
        ListZonesRepository(context.session),
        list_work_items_repository,
        list_evidences_repository,
    ).execute(context.principal.tenant_id, project.id, context.principal.name, context.now)
    data = {**project_info, **_dump(report)}
    data.pop("curve", None)
    return data


async def list_evidences(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, ListEvidencesInput)
    project, project_info = await _resolve_project(context, args)
    evidences = await ListEvidencesService(
        FindProjectRepository(context.session), ListEvidencesRepository(context.session)
    ).execute(context.principal.tenant_id, project.id, args.status, args.work_item_id)
    return {
        **project_info,
        "evidences": [
            {
                "id": item.id,
                "workItemId": item.work_item_id,
                "auditor": item.auditor,
                "result": item.result.value,
                "status": item.status.value,
                "flags": [flag.value for flag in item.flags],
                "registeredAt": item.registered_at.isoformat(),
                "photoCount": len(item.photos),
                "mediaCount": len(item.media),
            }
            for item in evidences
        ]
    }


async def get_evidence(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, EvidenceIdInput)
    project, project_info = await _resolve_project(context, args)
    evidences = await ListEvidencesService(
        FindProjectRepository(context.session), ListEvidencesRepository(context.session)
    ).execute(context.principal.tenant_id, project.id)
    evidence = next((item for item in evidences if item.id == args.evidence_id), None)
    if evidence is None:
        raise ToolError(f"No existe la evidencia {args.evidence_id} en el proyecto {project.id}")
    return {**project_info, **_dump(evidence)}


CAPTURE_LINK_INSTRUCTIONS = (
    "Entrega el enlace tal cual a la persona y pídele abrirlo en su teléfono, en la obra: ahí toma la foto "
    "(y si quiere un video) y la ubicación la entrega el GPS del teléfono. No necesita iniciar sesión. "
    f"El enlace sirve una vez y vence en {CAPTURE_LINK_MINUTES} minutos. Cuando diga que terminó, "
    "consulta get_capture_status con el captureId."
)


async def _create_capture_link(
    context: ToolContext,
    project,
    project_info: dict,
    work_item_id: str,
    result: Result,
    criteria_met: list[str],
    comment: str,
    progress_pct: float | None,
    media_file_ids: list[str],
) -> dict:
    capture, token = await CaptureService(context.session, context.storage).create(
        context.principal,
        context.channel,
        project.id,
        work_item_id,
        result,
        criteria_met,
        comment,
        context.now,
        progress_pct=progress_pct,
        media_file_ids=media_file_ids,
    )
    return {
        **project_info,
        "captureId": capture.id,
        "captureUrl": capture_url(token),
        "expiresAt": capture.expires_at.isoformat(),
        "includedMedia": len(capture.media_file_ids or []),
        "note": CAPTURE_LINK_INSTRUCTIONS,
    }


async def create_evidence(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, CreateEvidenceToolInput)
    project, project_info = await _resolve_project(context, args)
    if not args.photos:
        # Sin foto no hay evidencia: en vez de fallar, se prepara el enlace para que la persona la tome
        # con su teléfono (con el GPS del dispositivo). Los videos ya subidos quedan incluidos.
        media_ids = [await _media_file_id(context, item) for item in args.media]
        link = await _create_capture_link(
            context, project, project_info, args.work_item_id, args.result, args.criteria_met,
            args.comment, args.progress_pct, media_ids,
        )
        return {
            **link,
            "status": "capture_link_required",
            "message": (
                "La evidencia necesita al menos una foto tomada en la obra. No quedó registrada todavía: "
                "se creó un enlace de captura con estos datos. " + CAPTURE_LINK_INSTRUCTIONS
            ),
        }
    photos = []
    for photo in args.photos:
        file_id = await _file_id_from_input(
            context,
            photo.file_id,
            photo.data_base64,
            photo.filename,
            FileCategory.EVIDENCE_PHOTO,
            PHOTO_KINDS,
            MAX_PHOTO_BYTES,
            unsupported_message=UNSUPPORTED_PHOTO_MESSAGE,
        )
        photos.append({"fileId": file_id})

    media_attachments = [await _media_attachment(context, item) for item in args.media]
    request = CreateEvidenceInputSchema.model_validate(
        {
            "workItemId": args.work_item_id,
            "result": args.result,
            "criteriaMet": args.criteria_met,
            "comment": args.comment,
            "photos": photos,
            "progressPct": args.progress_pct,
        }
    )
    evidence = await CreateEvidenceFromFilesService(
        FindProjectRepository(context.session),
        ListWorkItemsRepository(context.session),
        ListEvidencesRepository(context.session),
        FindStoredFileRepository(context.session),
        SaveEvidenceRepository(context.session),
        context.storage,
    ).execute(context.principal, project.id, request, context.now)
    if media_attachments:
        await _attach_media(context, project.id, evidence.id, media_attachments)
    return {
        **project_info,
        "id": evidence.id,
        "workItemId": evidence.work_item_id,
        "status": evidence.status.value,
        "flags": [flag.value for flag in evidence.flags],
        "mediaCount": len(media_attachments),
        "geolocation": [
            {
                "photo": index + 1,
                "source": "file" if photo.lat is not None else "none",
                "lat": photo.lat,
                "lon": photo.lon,
            }
            for index, photo in enumerate(evidence.photos)
        ],
        "note": "La evidencia queda pendiente hasta que una persona con permiso de revisión la confirme o la rechace."
        + (
            ""
            if any(photo.lat is not None for photo in evidence.photos)
            else " Las fotos no traían GPS: quedó marcada sin ubicación. Para la próxima, usa request_capture_link para que la persona la tome con su teléfono."
        ),
    }


async def _attach_media(context: ToolContext, project_id: str, evidence_id: str, attachments: list[MediaAttachment]):
    return await AttachEvidenceMediaService(
        FindEvidenceByIdRepository(context.session),
        FindProjectRepository(context.session),
        FindStoredFileRepository(context.session),
        AddEvidenceMediaRepository(context.session),
    ).execute(context.principal, project_id, evidence_id, attachments, context.now)


async def attach_evidence_media(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, AttachEvidenceMediaToolInput)
    project, project_info = await _resolve_project(context, args)
    attachments = [await _media_attachment(context, item) for item in args.media]
    evidence = await _attach_media(context, project.id, args.evidence_id, attachments)
    return {**project_info, "id": evidence.id, "mediaCount": len(evidence.media), "status": evidence.status}


async def upload_media(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UploadMediaToolInput)
    filename = args.filename
    if args.file is not None:
        try:
            data = await download_remote_file(args.file.download_url, MAX_VIDEO_BYTES)
        except RemoteFileError as error:
            raise ToolError(error.message) from error
        filename = filename or args.file.file_name
    elif args.data_base64:
        data = _decode_base64(args.data_base64)
    else:
        raise ToolError("Adjunta el archivo en file o envíalo en dataBase64")
    kind = detect_file_kind(data)
    if kind in MEDIA_KINDS:
        category, allowed, max_bytes = FileCategory.EVIDENCE_MEDIA, MEDIA_KINDS, (MAX_VIDEO_BYTES if kind in VIDEO_KINDS else MAX_AUDIO_BYTES)
        media_type = "video" if kind in VIDEO_KINDS else "audio"
    elif kind in PHOTO_KINDS:
        category, allowed, max_bytes, media_type = FileCategory.EVIDENCE_PHOTO, PHOTO_KINDS, MAX_PHOTO_BYTES, "photo"
    else:
        raise ToolError(UNSUPPORTED_MEDIA_MESSAGE)
    stored_file = await StoreFileService(SaveStoredFileRepository(context.session), context.storage).execute(
        context.principal,
        category,
        data,
        filename,
        args.description,
        allowed,
        max_bytes,
        context.now,
        unsupported_message=UNSUPPORTED_MEDIA_MESSAGE,
    )
    next_step = (
        "Úsalo en create_evidence (photos[].fileId)."
        if media_type == "photo"
        else "Úsalo en create_evidence (media[].fileId) o en attach_evidence_media."
    )
    metadata = (stored_file.summary or {}).get("metadata") or {}
    has_position = "lat" in metadata and "lon" in metadata
    geo_note = (
        "El archivo trae ubicación GPS: se usará para georreferenciar la evidencia."
        if has_position
        else (
            "El archivo no trae ubicación GPS. No pidas ni inventes coordenadas: para que la evidencia quede "
            "georreferenciada, usa request_capture_link con la partida y pasa este fileId en mediaFileIds; "
            "la persona toma la foto con su teléfono y el GPS lo entrega el dispositivo."
        )
    )
    return {
        "fileId": stored_file.id,
        "mediaType": media_type,
        "kind": stored_file.kind,
        "sizeBytes": stored_file.size_bytes,
        "metadata": {key: metadata[key] for key in ("lat", "lon", "altitude", "capturedAt", "device") if key in metadata},
        "hasGpsPosition": has_position,
        # Sin GPS el siguiente paso es el enlace de captura, no registrar directo (quedaría sin ubicación).
        "note": geo_note if not has_position else f"{next_step} {geo_note}",
    }


async def request_capture_link(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, RequestCaptureLinkToolInput)
    project, project_info = await _resolve_project(context, args)
    return await _create_capture_link(
        context, project, project_info, args.work_item_id, args.result, args.criteria_met,
        args.comment, args.progress_pct, args.media_file_ids,
    )


async def get_capture_status(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, CaptureIdInput)
    return await CaptureService(context.session, context.storage).status(context.principal, args.capture_id, context.now)


async def review_evidence(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, ReviewEvidenceToolInput)
    project, project_info = await _resolve_project(context, args)
    decision = EvidenceStatus.VERIFIED if args.decision == "confirmar" else EvidenceStatus.REJECTED
    evidence = await ReviewEvidenceService(
        FindEvidenceByIdRepository(context.session),
        FindProjectRepository(context.session),
        UpdateEvidenceReviewRepository(context.session),
        FindWorkItemByIdRepository(context.session),
    ).execute(
        project.id,
        args.evidence_id,
        context.principal,
        ReviewEvidenceSchema(
            status=decision,
            rejection_reason=args.rejection_reason,
            progress_pct=args.progress_pct,
            result=Result(args.result) if args.result else None,
        ),
    )
    return {**project_info, "id": evidence.id, "status": evidence.status.value, "result": evidence.result.value, "reviewedBy": evidence.reviewed_by}


async def update_evidence(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UpdateEvidenceToolInput)
    project, project_info = await _resolve_project(context, args)
    evidence = await UpdateEvidenceService(
        FindEvidenceByIdRepository(context.session),
        FindWorkItemByIdRepository(context.session),
        UpdateEvidenceDetailsRepository(context.session),
    ).execute(context.principal, project.id, args.evidence_id, args.result, args.criteria_met, args.comment)
    return {
        **project_info,
        "id": evidence.id,
        "workItemId": evidence.work_item_id,
        "result": evidence.result,
        "criteriaMet": evidence.criteria_met,
        "comment": evidence.comment,
        "status": evidence.status,
    }


async def list_payment_statements(context: ToolContext, args: BaseModel) -> dict:
    project, project_info = await _resolve_project(context, args)
    statements = await ListPaymentStatementsService(
        FindPaymentProjectService(FindProjectRepository(context.session)),
        ListPaymentStatementsRepository(context.session),
    ).execute(context.principal.tenant_id, project.id)
    return {**project_info, "paymentStatements": [_dump(statement) for statement in statements]}


async def list_criteria_proposals(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, CriteriaProposalsInput)
    project, project_info = await _resolve_project(context, args)
    proposals = await ListCriteriaProposalsService(
        FindProjectRepository(context.session), ListCriteriaProposalsRepository(context.session)
    ).execute(context.principal.tenant_id, project.id, args.level, args.discipline, args.status)
    return {**project_info, "criteriaProposals": [_dump(proposal) for proposal in proposals]}


async def get_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, PaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await GetPaymentStatementService(
        FindPaymentProjectService(FindProjectRepository(context.session)),
        FindPaymentStatementRepository(context.session),
    ).execute(context.principal.tenant_id, project.id, args.number)
    return {**project_info, **_dump(statement)}


def _statement_result(project_info: dict, statement: PaymentStatementSchema) -> dict:
    """Resumen del estado de pago para el modelo, sin las líneas (están en get_payment_statement)."""
    data = _dump(statement)
    data.pop("lines", None)
    return {**project_info, **data}


def _statement_loader(context: ToolContext) -> LoadPaymentStatementService:
    return LoadPaymentStatementService(
        FindPaymentProjectService(FindProjectRepository(context.session)),
        FindPaymentStatementRepository(context.session),
    )


def _statement_calculator(context: ToolContext) -> CalculatePaymentStatementService:
    return CalculatePaymentStatementService(
        ListBudgetChaptersRepository(context.session),
        ListWorkItemsRepository(context.session),
        ListEvidencesRepository(context.session),
    )


async def prepare_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, PreparePaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await CreatePaymentStatementService(
        FindPaymentProjectService(FindProjectRepository(context.session)),
        ListPaymentStatementsRepository(context.session),
        _statement_calculator(context),
        SavePaymentStatementRepository(context.session),
    ).execute(context.principal, project.id, CreatePaymentStatementSchema(cutoff_date=args.cutoff_date), context.now)
    return _statement_result(project_info, statement)


async def recalculate_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, PaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await RecalculatePaymentStatementService(
        _statement_loader(context),
        ListPaymentStatementsRepository(context.session),
        _statement_calculator(context),
        SavePaymentStatementRepository(context.session),
    ).execute(context.principal, project.id, args.number, context.now)
    return _statement_result(project_info, statement)


async def update_declared_progress(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UpdateDeclaredProgressInput)
    project, project_info = await _resolve_project(context, args)
    statement = await UpdateDeclaredProgressService(
        _statement_loader(context),
        SavePaymentStatementRepository(context.session),
    ).execute(
        context.principal,
        project.id,
        args.number,
        args.work_item_id,
        UpdateDeclaredProgressSchema(declared_pct=Decimal(str(args.declared_pct))),
        context.now,
    )
    line = next((line for line in statement.lines if line.work_item_id == args.work_item_id), None)
    return {**_statement_result(project_info, statement), "line": _dump(line) if line else None}


async def submit_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, PaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await SubmitPaymentStatementService(
        _statement_loader(context),
        SavePaymentStatementRepository(context.session),
    ).execute(context.principal, project.id, args.number, context.now)
    return _statement_result(project_info, statement)


def _review_service(context: ToolContext) -> ReviewPaymentStatementService:
    return ReviewPaymentStatementService(_statement_loader(context), SavePaymentStatementRepository(context.session))


async def approve_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, PaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await _review_service(context).approve(context.principal, project.id, args.number, context.now)
    return _statement_result(project_info, statement)


async def observe_payment_statement(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, ObservePaymentStatementInput)
    project, project_info = await _resolve_project(context, args)
    statement = await _review_service(context).observe(
        context.principal, project.id, args.number, args.comment, context.now
    )
    return _statement_result(project_info, statement)


async def list_documents(context: ToolContext, _: BaseModel) -> dict:
    files = await ListStoredFilesRepository(context.session).execute(
        context.principal.tenant_id, FileCategory.DOCUMENT.value
    )
    return {
        "documents": [
            {
                "id": item.id,
                "filename": item.filename,
                "kind": item.kind,
                "description": item.description,
                "uploadedBy": item.uploaded_by_name,
                "createdAt": item.created_at.isoformat(),
            }
            for item in files
        ]
    }


async def get_document(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, DocumentIdInput)
    stored_file = await FindStoredFileRepository(context.session).execute(context.principal.tenant_id, args.document_id)
    if stored_file is None or stored_file.category != FileCategory.DOCUMENT.value:
        raise ToolError("No se encontró el documento")
    return _dump(build_stored_file_schema(stored_file, context.now))


async def upload_document(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UploadDocumentToolInput)
    if args.file_id:
        source = await FindStoredFileRepository(context.session).execute(context.principal.tenant_id, args.file_id)
        if source is None:
            raise ToolError(f"No se encontró el archivo {args.file_id}")
        data = await context.storage.load(source.storage_key)
        filename = args.filename or source.filename
    elif args.data_base64:
        data = _decode_base64(args.data_base64)
        filename = args.filename
    else:
        raise ToolError("Indica fileId o dataBase64")

    stored_file = await StoreFileService(SaveStoredFileRepository(context.session), context.storage).execute(
        context.principal,
        FileCategory.DOCUMENT,
        data,
        filename,
        args.description,
        DOCUMENT_KINDS,
        MAX_DOCUMENT_BYTES,
        context.now,
    )
    return {"id": stored_file.id, "filename": stored_file.filename, "kind": stored_file.kind, "summary": stored_file.summary}


async def list_users(context: ToolContext, _: BaseModel) -> dict:
    users = await ListTenantUsersService(ListTenantUsersRepository(context.session)).execute(context.principal.tenant_id)
    return {"users": [_dump(user) for user in users]}


async def update_user_permissions(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UpdateUserPermissionsToolInput)
    user = await ReplaceTenantUserPermissionsService(
        FindTenantUserRepository(context.session),
        ReplaceTenantUserPermissionsRepository(context.session),
    ).execute(context.principal.tenant_id, args.user_id, args.permissions, grantor=context.principal)
    return _dump(user)


async def update_user(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, UpdateUserToolInput)
    changes = {key: value for key, value in (("name", args.name), ("isActive", args.is_active)) if value is not None}
    if not changes:
        raise ToolError("Indica qué cambiar: name o isActive")
    user = await UpdateTenantUserService(
        FindTenantUserRepository(context.session),
        SaveTenantUserRepository(context.session),
    ).execute(
        context.principal.tenant_id,
        args.user_id,
        UpdateTenantUserRequestSchema.model_validate(changes),
        grantor=context.principal,
    )
    return _dump(user)


async def get_my_access(context: ToolContext, _: BaseModel) -> dict:
    principal = context.principal
    return {
        "name": principal.name,
        "email": principal.email,
        "company": principal.company,
        "organization": {"slug": principal.tenant_slug, "name": principal.tenant_name},
        # Los de la organización valen en todos los proyectos; los de projectPermissions se suman en cada uno.
        "permissions": principal.base_permissions(),
        "projectPermissions": principal.project_permissions,
    }


async def list_activity(context: ToolContext, args: BaseModel) -> dict:
    assert isinstance(args, ListActivityToolInput)
    logs = await ListActivityService(ListActivityRepository(context.session)).execute(
        context.principal.tenant_id, args.user_id, None, None, args.limit, viewer=context.principal
    )
    return {
        "activity": [
            {
                "userName": log.user_name,
                "channel": log.channel,
                "summary": log.summary,
                "status": log.status,
                "createdAt": log.created_at.isoformat(),
            }
            for log in logs
        ]
    }


READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}
WRITE = {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False}

TOOLS: list[ToolDefinition] = [
    ToolDefinition("get_my_access", "Mis permisos", "Devuelve quién eres, tu empresa, tu organización y tus permisos por módulo: los de la organización valen en todos los proyectos y los de projectPermissions se suman en cada proyecto.", NoInput, get_my_access, annotations=READ_ONLY),
    ToolDefinition("create_project", "Crear proyecto", "Crea un proyecto (obra) en borrador con su nombre y, opcionalmente, dirección y fechas planificadas de inicio y término. Hazlo solo si la persona lo pidió. Las partidas, la geocerca y la activación se completan después en el portal.", CreateProjectToolInput, create_project, ((Module.PLAN, PermissionAction.WRITE),), is_write=True, module="plan", annotations=WRITE, organization_only=True),
    ToolDefinition("list_projects", "Listar proyectos", "Proyectos de la organización con id, nombre, estado (borrador, activo, archivado), fecha de corte, fecha de trabajo (today) y cuál se usa si no indicas projectId (isDefault).", NoInput, list_projects, PROJECT_VIEW_PERMISSIONS, module="plan", annotations=READ_ONLY),
    ToolDefinition("get_project_overview", "Proyecto y partidas", "Proyecto con recintos y partidas: peso en centésimas de punto (weightBp, 10.000 = 100%), fecha del plan, criterios, estado calculado y etiquetas secundarias (statusNotes: en_revision, observada). Acepta projectId.", ProjectInput, get_project_overview, PROJECT_VIEW_PERMISSIONS, module="plan", annotations=READ_ONLY),
    ToolDefinition("get_dashboard", "Panel de avance", "Avance real, avance del plan, desviación en puntos y días, partidas atrasadas, estado de cada partida y sus etiquetas secundarias (statusNotes: en_revision, observada). Una partida atrasada puede estar además en revisión u observada. Acepta projectId.", ProjectInput, get_dashboard, DASHBOARD_VIEW_PERMISSIONS, module="dashboard", annotations=READ_ONLY),
    ToolDefinition("get_report", "Informe de avance", "Informe para el mandante: resumen, estado por recinto, hallazgos, partidas atrasadas y evidencias que respaldan el avance. Acepta projectId.", ProjectInput, get_report, ((Module.REPORT, PermissionAction.READ),), module="report", annotations=READ_ONLY),
    ToolDefinition("list_evidences", "Listar evidencias", "Lista evidencias de un proyecto, con filtro opcional por estado o partida. Acepta projectId.", ListEvidencesInput, list_evidences, ((Module.EVIDENCE, PermissionAction.READ), (Module.REVIEW, PermissionAction.READ)), module="evidence", annotations=READ_ONLY),
    ToolDefinition("get_evidence", "Ver evidencia", "Detalle de una evidencia: fotos (con enlace temporal), ubicación, banderas y revisión.", EvidenceIdInput, get_evidence, ((Module.EVIDENCE, PermissionAction.READ), (Module.REVIEW, PermissionAction.READ)), module="evidence", annotations=READ_ONLY),
    ToolDefinition("create_evidence", "Registrar evidencia", "Registra una evidencia con 1 a 3 fotos (fileId de upload_media) y, opcionalmente, videos o audios. Si no hay foto, o las fotos no traen GPS, usa request_capture_link; si llamas sin fotos, se crea ese enlace automáticamente. La ubicación y la hora salen solo de los metadatos de los archivos o del teléfono; no se aceptan coordenadas escritas. Queda pendiente de revisión. Acepta projectId.", CreateEvidenceToolInput, create_evidence, ((Module.EVIDENCE, PermissionAction.WRITE),), is_write=True, module="evidence", annotations=WRITE),
    ToolDefinition("request_capture_link", "Enlace para capturar evidencia", "Forma recomendada de registrar una evidencia: crea un enlace de un solo uso para que la persona tome la foto o el video con su teléfono y la ubicación la entregue el GPS del dispositivo. Indica la partida, el resultado, los criterios y el comentario; la persona solo captura y envía. Acepta projectId.", RequestCaptureLinkToolInput, request_capture_link, ((Module.EVIDENCE, PermissionAction.WRITE),), is_write=True, module="evidence", annotations=WRITE, meta={"openai/toolInvocation/invoking": "Creando enlace de captura", "openai/toolInvocation/invoked": "Enlace de captura listo"}),
    ToolDefinition("get_capture_status", "Estado de la captura", "Indica si la persona ya usó el enlace de captura y, si lo hizo, la evidencia registrada con sus banderas y si trae ubicación.", CaptureIdInput, get_capture_status, ((Module.EVIDENCE, PermissionAction.WRITE),), module="evidence", annotations=READ_ONLY),
    ToolDefinition("update_evidence", "Corregir evidencia", "Corrige el resultado, los criterios cumplidos o el comentario de una evidencia que sigue pendiente. No cambia fotos ni banderas. Solo quien la registró o quien puede revisar. Acepta projectId.", UpdateEvidenceToolInput, update_evidence, ((Module.EVIDENCE, PermissionAction.WRITE),), is_write=True, module="evidence", annotations=WRITE),
    ToolDefinition("upload_media", "Subir foto, video o audio", "Guarda una foto, un video (MP4, MOV, WEBM) o un audio (M4A, MP3, WAV, OGG) adjunto en el chat (parámetro file) y devuelve su fileId y los metadatos que traiga (ubicación GPS y fecha de captura) para georreferenciar la evidencia. Máximo 10 MB por foto, 40 MB por video y 15 MB por audio.", UploadMediaToolInput, upload_media, ((Module.EVIDENCE, PermissionAction.WRITE),), is_write=True, module="evidence", annotations=WRITE, meta={"openai/fileParams": ["file"]}),
    ToolDefinition("attach_evidence_media", "Adjuntar video o audio", "Agrega hasta 5 videos o audios a una evidencia pendiente. Solo quien la registró o quien puede revisar. Acepta projectId.", AttachEvidenceMediaToolInput, attach_evidence_media, ((Module.EVIDENCE, PermissionAction.WRITE),), is_write=True, module="evidence", annotations=WRITE),
    ToolDefinition("review_evidence", "Revisar evidencia", "Confirma o rechaza una evidencia pendiente. Rechazar exige motivo. Al confirmar se puede indicar result (por ejemplo cumple) si el resultado final no coincide con el que declaró el auditor. Hazlo solo si la persona lo pidió explícitamente. Para revisar, abre la evidencia con get_evidence y revisa fotos, banderas, videos y audios.", ReviewEvidenceToolInput, review_evidence, ((Module.REVIEW, PermissionAction.APPROVE),), is_write=True, module="review", annotations=WRITE),
    ToolDefinition("list_criteria_proposals", "Listar criterios propuestos", "Criterios de revisión propuestos desde las especialidades (eléctrica, sanitaria, estructura), los planos de referencia y la memoria, para partidas existentes: texto, partida, piso, disciplina, origen (por ejemplo ELE-01 · EL-TABL), método (reglas o modelo) y estado (propuesto, aceptado o descartado). Filtra por piso, disciplina y estado. Proponer, aceptar, editar o descartar se hace en la web. Acepta projectId.", CriteriaProposalsInput, list_criteria_proposals, ((Module.PLAN, PermissionAction.READ),), module="plan", annotations=READ_ONLY),
    ToolDefinition("list_payment_statements", "Listar estados de pago", "Estados de pago del proyecto con número, fecha de corte, estado (borrador, enviado, aprobado, observado) y totales en UF y en pesos. Se paga lo verificado con evidencias aprobadas. Acepta projectId.", ProjectInput, list_payment_statements, ((Module.BUDGET, PermissionAction.READ),), module="budget", annotations=READ_ONLY),
    ToolDefinition("get_payment_statement", "Ver estado de pago", "Detalle de un estado de pago por número: por partida, monto contratado, avance declarado y verificado, monto por verificar, acumulado, anterior y del período, con las evidencias aprobadas que lo respaldan; y el resumen con gastos generales, utilidades, neto, retención, IVA y total a pagar. Acepta projectId.", PaymentStatementInput, get_payment_statement, ((Module.BUDGET, PermissionAction.READ),), module="budget", annotations=READ_ONLY),
    ToolDefinition("prepare_payment_statement", "Preparar estado de pago", "Prepara en borrador el siguiente estado de pago del proyecto (activo) a una fecha de corte. Se paga lo verificado con evidencias aprobadas hasta esa fecha; lo declarado que falta verificar queda por verificar. Hay uno sin aprobar a la vez. Devuelve el resumen; el detalle por partida está en get_payment_statement. Acepta projectId.", PreparePaymentStatementInput, prepare_payment_statement, ((Module.BUDGET, PermissionAction.WRITE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("recalculate_payment_statement", "Recalcular estado de pago", "Vuelve a calcular un estado de pago en borrador u observado con las evidencias aprobadas y el contrato actuales. Mantiene su número, su fecha de corte y el avance declarado que se editó. Acepta projectId.", PaymentStatementInput, recalculate_payment_statement, ((Module.BUDGET, PermissionAction.WRITE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("update_declared_progress", "Cambiar avance declarado", "Cambia el avance que declara la constructora (0 a 100) en una partida de un estado de pago en borrador u observado. No cambia lo que se paga, que sale de lo verificado: cambia lo declarado y lo que queda por verificar. Acepta projectId.", UpdateDeclaredProgressInput, update_declared_progress, ((Module.BUDGET, PermissionAction.WRITE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("submit_payment_statement", "Enviar estado de pago", "Envía al mandante un estado de pago en borrador u observado. Hazlo solo si la persona lo pidió explícitamente. Acepta projectId.", PaymentStatementInput, submit_payment_statement, ((Module.BUDGET, PermissionAction.WRITE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("approve_payment_statement", "Aprobar estado de pago", "El mandante aprueba un estado de pago enviado; después ya no se puede modificar. Hazlo solo si la persona lo pidió explícitamente y después de revisarlo con get_payment_statement. Acepta projectId.", PaymentStatementInput, approve_payment_statement, ((Module.BUDGET, PermissionAction.APPROVE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("observe_payment_statement", "Observar estado de pago", "El mandante devuelve a la constructora un estado de pago enviado, con un comentario de qué corregir. Hazlo solo si la persona lo pidió explícitamente. Acepta projectId.", ObservePaymentStatementInput, observe_payment_statement, ((Module.BUDGET, PermissionAction.APPROVE),), is_write=True, module="budget", annotations=WRITE),
    ToolDefinition("list_documents", "Listar documentos", "Lista planos y documentos de la obra (PDF, DWG, DXF e imágenes).", NoInput, list_documents, ((Module.PLAN, PermissionAction.READ),), module="plan", annotations=READ_ONLY),
    ToolDefinition("get_document", "Ver documento", "Datos de un documento: tipo, tamaño, enlace temporal y resumen (capas y entidades de DXF, versión de DWG, páginas de PDF).", DocumentIdInput, get_document, ((Module.PLAN, PermissionAction.READ),), module="plan", annotations=READ_ONLY),
    ToolDefinition("upload_document", "Subir documento", "Guarda un plano o documento (PDF, DWG, DXF o imagen) en la obra, desde un adjunto o en base64.", UploadDocumentToolInput, upload_document, ((Module.PLAN, PermissionAction.WRITE),), is_write=True, module="plan", annotations=WRITE),
    ToolDefinition("list_users", "Listar usuarios", "Lista los usuarios de la organización con sus permisos por módulo.", NoInput, list_users, ((Module.USERS, PermissionAction.READ),), module="users", annotations=READ_ONLY),
    ToolDefinition("update_user_permissions", "Cambiar permisos", "Reemplaza los permisos de otro usuario. Solo puedes otorgar permisos que tú tienes.", UpdateUserPermissionsToolInput, update_user_permissions, ((Module.USERS, PermissionAction.WRITE),), is_write=True, module="users", annotations=WRITE),
    ToolDefinition("update_user", "Cambiar usuario", "Cambia el nombre de un usuario o lo activa o desactiva. No toca contraseñas. Solo puedes actuar sobre usuarios cuyos permisos tú también tienes.", UpdateUserToolInput, update_user, ((Module.USERS, PermissionAction.WRITE),), is_write=True, module="users", annotations=WRITE),
    ToolDefinition("list_activity", "Ver actividad", "Últimas acciones registradas. Sin permiso de usuarios, solo las tuyas.", ListActivityToolInput, list_activity, annotations=READ_ONLY),
]

TOOLS_BY_NAME = {tool.name: tool for tool in TOOLS}


def available_tools(principal: TenantPrincipalSchema, allow_write: bool) -> list[ToolDefinition]:
    return [tool for tool in TOOLS if tool.is_offered_to(principal) and (allow_write or not tool.is_write)]


def parse_tool_input(tool: ToolDefinition, raw: dict) -> BaseModel:
    try:
        return tool.input_model.model_validate(raw or {})
    except ValidationError as error:
        first = error.errors()[0]
        location = ".".join(str(part) for part in first["loc"]) or "entrada"
        raise ToolError(f"Revisa «{location}»: {first['msg']}") from error


DOMAIN_ERRORS = (BadRequestException, NotFoundException, ForbiddenException, ConflictException)
