from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_demo_reset_enabled_guard import require_demo_reset_enabled
from src.core.guards.require_permission_guard import require_permission
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.seed.services.reset_seed_service import ResetSeedService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import FindTenantUserByEmailRepository
from src.modules.tenant_user.repositories.save_tenant_user_repository import SaveTenantUserRepository
from src.modules.tenant_user.services.bootstrap_demo_users_service import BootstrapDemoUsersService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["seed"])


# El flag se revisa antes del permiso, para que el reinicio apagado responda 404 a cualquiera.
# El registro de actividad lo escribe ActivityLogMiddleware para cada POST de un usuario de organización.
@router.post(
    "/seed/reset",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_demo_reset_enabled)],
)
async def reset_seed(
    principal: TenantPrincipalSchema = Depends(require_permission(Module.PLAN, PermissionAction.APPROVE)),
    session: AsyncSession = Depends(get_session),
) -> None:
    reset_seed_service = ResetSeedService(
        LoadSeedService(ReplaceSeedDataRepository(session)),
        BootstrapDemoUsersService(
            FindTenantRepository(session),
            FindTenantUserByEmailRepository(session),
            FindProjectRepository(session),
            SaveTenantUserRepository(session),
        ),
    )
    await reset_seed_service.execute(principal.tenant_id)
