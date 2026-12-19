from src.modules.activity.repositories.list_activity_repository import ListActivityRepository
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.activity_schemas import ActivitySchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

MAX_ACTIVITY_LIMIT = 200


class ListActivityService:
    def __init__(self, list_activity_repository: ListActivityRepository):
        self.list_activity_repository = list_activity_repository

    async def execute(
        self,
        tenant_id: str,
        user_id: str | None,
        channel: str | None,
        before_id: int | None,
        limit: int,
        viewer: TenantPrincipalSchema | None = None,
    ) -> list[ActivitySchema]:
        # Sin permiso para ver usuarios, cada persona ve solo su propio registro.
        if viewer is not None and not viewer.has_permission(Module.USERS, PermissionAction.READ):
            user_id = viewer.user_id

        logs = await self.list_activity_repository.execute(
            tenant_id,
            user_id,
            channel,
            before_id,
            max(1, min(limit, MAX_ACTIVITY_LIMIT)),
        )
        return [ActivitySchema.model_validate(log) for log in logs]
