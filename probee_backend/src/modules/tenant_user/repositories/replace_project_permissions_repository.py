from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.project_permission_model import ProjectPermission
from src.modules.tenant_user.models.tenant_user_model import TenantUser


class ReplaceProjectPermissionsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        user: TenantUser,
        project_id: str,
        permissions: dict[str, list[str]],
        granted_by: str | None,
        now: datetime,
    ) -> TenantUser:
        """Reemplaza los permisos de la persona en ese proyecto; los de otros proyectos no se tocan. Vacío: la quita."""
        user.project_permissions[:] = [grant for grant in user.project_permissions if grant.project_id != project_id]
        await self.session.flush()
        user.project_permissions.extend(
            ProjectPermission(
                tenant_id=user.tenant_id,
                project_id=project_id,
                module=module,
                action=action,
                granted_by=granted_by,
                granted_at=now,
            )
            for module, actions in permissions.items()
            for action in actions
        )
        await self.session.commit()
        await self.session.refresh(user, attribute_names=["project_permissions", "permissions", "tenant"])
        return user
