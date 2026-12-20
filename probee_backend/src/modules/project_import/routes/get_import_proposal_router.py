from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.clients.tenant_llm_factory import describe_tenant_llm, get_llm_client_for_tenant, is_tenant_llm_ready
from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.activity.services.record_activity_service import record_activity
from src.modules.project_import.services.build_import_proposal_service import BuildImportProposalService
from src.modules.stored_file.repositories.save_stored_file_repository import SaveStoredFileRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.module_enum import Module
from src.shared.helpers.llm.estimate_llm_cost_helper import estimate_llm_usage
from src.shared.helpers.imports.hide_proposal_costs_helper import hide_proposal_costs
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.activity_schemas import ActivityEntrySchema
from src.shared.schemas.import_proposal_schemas import ImportProposalSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project-import"])


@router.get(
    "/projects/{project_id}/imports/proposal",
    response_model=ImportProposalSchema,
    status_code=status.HTTP_200_OK,
)
async def get_import_proposal(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ImportProposalSchema:
    tenant = await FindTenantRepository(session).execute(principal.tenant_id)

    async def record_usage(totals: dict) -> None:
        """Deja en la actividad cuántos tokens costó transcribir el presupuesto o la Gantt en PDF."""
        provider, model = describe_tenant_llm(tenant)
        usage = estimate_llm_usage(provider.value, model or "", totals["inputTokens"], totals["outputTokens"], totals["calls"])
        summary = f"Lectura de PDF con el modelo: {usage['totalTokens']:,} tokens".replace(",", ".")
        summary += f" (≈ US$ {usage['cost']['total']:.4f})" if usage["cost"] else " (sin tarifa conocida)"
        await record_activity(
            ActivityEntrySchema(
                tenant_id=principal.tenant_id,
                user_id=principal.user_id,
                user_name=principal.name,
                user_email=principal.email,
                channel=ActivityChannel.WEB,
                action="project_import.pdf_usage",
                module=Module.PLAN.value,
                summary=summary,
                details={"projectId": project_id, "usage": usage},
            )
        )

    # Sin asistente en la organización (módulo apagado o sin modelo listo), la ficha no se lee.
    has_assistant = tenant is not None and Module.ASSISTANT.value in tenant.enabled_modules and is_tenant_llm_ready(tenant)
    proposal = await BuildImportProposalService(
        FindProjectRepository(session),
        ListProjectDocumentsRepository(session),
        SaveStoredFileRepository(session),
        get_storage_client(),
        lambda: get_llm_client_for_tenant(tenant) if has_assistant else None,
        record_usage,
    ).execute(principal.tenant_id, project_id)
    if principal.has_permission(Module.BUDGET, PermissionAction.READ):
        return proposal
    return hide_proposal_costs(proposal)
