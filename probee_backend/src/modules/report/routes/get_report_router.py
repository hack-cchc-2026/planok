from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.core.guards.require_permission_guard import require_permission
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.modules.report.services.get_report_service import GetReportService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.report_schema import ReportSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["report"])


def build_get_report_service(session: AsyncSession) -> GetReportService:
    find_project_repository = FindProjectRepository(session)
    list_work_items_repository = ListWorkItemsRepository(session)
    list_evidences_repository = ListEvidencesRepository(session)
    get_dashboard_service = GetDashboardService(
        find_project_repository,
        list_work_items_repository,
        list_evidences_repository,
    )
    return GetReportService(
        get_dashboard_service,
        find_project_repository,
        ListZonesRepository(session),
        list_work_items_repository,
        list_evidences_repository,
    )


@router.get(
    "/projects/{project_id}/report",
    response_model=ReportSchema,
    status_code=status.HTTP_200_OK,
)
async def get_report(
    project_id: str,
    actor: TenantPrincipalSchema = Depends(require_project_permission(Module.REPORT, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> ReportSchema:
    return await build_get_report_service(session).execute(actor.tenant_id, project_id, actor.name)


@router.get(
    "/report",
    response_model=ReportSchema,
    status_code=status.HTTP_200_OK,
    deprecated=True,
    summary="Informe del primer proyecto activo (usa /projects/{projectId}/report)",
)
async def get_report_of_default_project(
    actor: TenantPrincipalSchema = Depends(require_permission(Module.REPORT, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> ReportSchema:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(actor.tenant_id)
    return await build_get_report_service(session).execute(actor.tenant_id, project.id, actor.name)
