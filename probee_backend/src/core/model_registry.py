"""Importa todos los modelos para que SQLAlchemy y Alembic conozcan cada tabla."""

from src.modules.evidence.models.evidence_model import Evidence  # noqa: F401
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto  # noqa: F401
from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin  # noqa: F401
from src.modules.project.models.project_model import Project  # noqa: F401
from src.modules.project.models.work_item_model import WorkItem  # noqa: F401
from src.modules.project.models.zone_model import Zone  # noqa: F401
from src.modules.tenant.models.tenant_model import Tenant  # noqa: F401
from src.modules.tenant_user.models.tenant_user_model import TenantUser  # noqa: F401
from src.modules.tenant_user.models.tenant_user_permission_model import (  # noqa: F401
    TenantUserPermission,
)
