from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.tenant_llm_factory import (
    describe_tenant_llm,
    get_llm_client_for_tenant,
    is_tenant_llm_ready,
)
from src.core.clients.storage_client import get_storage_client
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.core.database import get_session
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.require_permission_guard import require_permission
from src.modules.assistant.repositories.assistant_conversation_repository import (
    AssistantConversationRepository,
)
from src.modules.assistant.services.assistant_service import MAX_ATTACHMENTS, AssistantService
from src.modules.stored_file.repositories.save_stored_file_repository import (
    SaveStoredFileRepository,
)
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.file_constants import DOCUMENT_KINDS, MAX_DOCUMENT_BYTES
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.assistant_schemas import (
    AssistantConversationSchema,
    AssistantConversationSummarySchema,
    AssistantStatusSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["assistant"])

require_assistant = require_permission(Module.ASSISTANT, PermissionAction.READ)


@router.get("/assistant/status", response_model=AssistantStatusSchema, status_code=status.HTTP_200_OK)
async def assistant_status(
    principal: TenantPrincipalSchema = Depends(require_assistant),
    session: AsyncSession = Depends(get_session),
) -> AssistantStatusSchema:
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)
    is_available = is_tenant_llm_ready(tenant)
    return AssistantStatusSchema(
        is_available=is_available,
        can_write=principal.has_permission(Module.ASSISTANT, PermissionAction.WRITE),
        model=describe_tenant_llm(tenant)[1] if is_available else None,
        accepted_files=["jpg", "png", "webp", "gif", "pdf", "dwg", "dxf"],
    )


@router.get(
    "/assistant/conversations",
    response_model=list[AssistantConversationSummarySchema],
    status_code=status.HTTP_200_OK,
)
async def list_conversations(
    principal: TenantPrincipalSchema = Depends(require_assistant),
    session: AsyncSession = Depends(get_session),
) -> list[AssistantConversationSummarySchema]:
    conversations = await AssistantConversationRepository(session).list_for_user(principal.tenant_id, principal.user_id)
    return [AssistantConversationSummarySchema.model_validate(item) for item in conversations]


@router.get(
    "/assistant/conversations/{conversation_id}",
    response_model=AssistantConversationSchema,
    status_code=status.HTTP_200_OK,
)
async def get_conversation(
    conversation_id: str,
    principal: TenantPrincipalSchema = Depends(require_assistant),
    session: AsyncSession = Depends(get_session),
) -> AssistantConversationSchema:
    conversation = await AssistantConversationRepository(session).find(principal.tenant_id, principal.user_id, conversation_id)
    if conversation is None:
        raise NotFoundException("No se encontró la conversación")
    service = AssistantService(session, get_llm_client_for_tenant(None), get_storage_client())
    return service.build_view(conversation, principal.tenant_id, datetime.now(timezone.utc))


@router.delete("/assistant/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    principal: TenantPrincipalSchema = Depends(require_assistant),
    session: AsyncSession = Depends(get_session),
) -> None:
    repository = AssistantConversationRepository(session)
    conversation = await repository.find(principal.tenant_id, principal.user_id, conversation_id)
    if conversation is None:
        raise NotFoundException("No se encontró la conversación")
    await repository.delete(conversation)


@router.post("/assistant/messages", response_model=AssistantConversationSchema, status_code=status.HTTP_200_OK)
async def send_message(
    text: str = Form(default=""),
    conversation_id: str | None = Form(default=None, alias="conversationId"),
    files: list[UploadFile] = File(default=[]),
    principal: TenantPrincipalSchema = Depends(require_assistant),
    session: AsyncSession = Depends(get_session),
) -> AssistantConversationSchema:
    """Multipart: «text», «conversationId» opcional y hasta 5 archivos en «files» (fotos, PDF, DWG o DXF)."""
    now = datetime.now(timezone.utc)
    if len(files) > MAX_ATTACHMENTS:
        raise BadRequestException(f"Adjunta hasta {MAX_ATTACHMENTS} archivos", "files")

    store_file_service = StoreFileService(SaveStoredFileRepository(session), get_storage_client())
    attachments = [
        await store_file_service.execute(
            principal,
            FileCategory.ATTACHMENT,
            await upload.read(MAX_DOCUMENT_BYTES + 1),
            upload.filename,
            "",
            DOCUMENT_KINDS,
            MAX_DOCUMENT_BYTES,
            now,
        )
        for upload in files
    ]
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)
    service = AssistantService(session, get_llm_client_for_tenant(tenant), get_storage_client())
    return await service.send_message(principal, conversation_id or None, text, attachments, now)
