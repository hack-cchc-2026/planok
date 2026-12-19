from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.modules.tenant.services.tenant_llm_settings_service import TenantLlmSettingsService
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_llm_schemas import (
    ListTenantLlmModelsSchema,
    TenantLlmModelsSchema,
    TenantLlmSettingsSchema,
    TenantLlmTestResultSchema,
    UpdateTenantLlmSettingsSchema,
)

router = APIRouter(tags=["platform"])


def _service(session: AsyncSession) -> TenantLlmSettingsService:
    return TenantLlmSettingsService(FindTenantRepository(session), SaveTenantRepository(session))


@router.get("/platform/tenants/{tenant_id}/llm", response_model=TenantLlmSettingsSchema, status_code=status.HTTP_200_OK)
async def get_tenant_llm_settings(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantLlmSettingsSchema:
    return await _service(session).get(tenant_id)


@router.put("/platform/tenants/{tenant_id}/llm", response_model=TenantLlmSettingsSchema, status_code=status.HTTP_200_OK)
async def update_tenant_llm_settings(
    tenant_id: str,
    request: UpdateTenantLlmSettingsSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantLlmSettingsSchema:
    return await _service(session).update(tenant_id, request)


@router.post("/platform/tenants/{tenant_id}/llm/test", response_model=TenantLlmTestResultSchema, status_code=status.HTTP_200_OK)
async def test_tenant_llm_settings(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantLlmTestResultSchema:
    return await _service(session).test(tenant_id)


@router.post("/platform/tenants/{tenant_id}/llm/models", response_model=TenantLlmModelsSchema, status_code=status.HTTP_200_OK)
async def list_tenant_llm_models(
    tenant_id: str,
    request: ListTenantLlmModelsSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantLlmModelsSchema:
    return await _service(session).list_models(tenant_id, request)
