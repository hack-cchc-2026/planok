from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.report.services.get_report_service import GetReportService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.report_schema import ReportSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["report"])


@router.get(
    "/report",
    response_model=ReportSchema,
    status_code=status.HTTP_200_OK,
)
async def get_report(
    actor: TenantPrincipalSchema = Depends(require_permission(Module.REPORT, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> ReportSchema:
    find_project_repository = FindProjectRepository(session)
    list_work_items_repository = ListWorkItemsRepository(session)
    list_evidences_repository = ListEvidencesRepository(session)
    get_dashboard_service = GetDashboardService(
        find_project_repository,
        list_work_items_repository,
        list_evidences_repository,
    )
    get_report_service = GetReportService(
        get_dashboard_service,
        find_project_repository,
        ListZonesRepository(session),
        list_work_items_repository,
        list_evidences_repository,
    )
    return await get_report_service.execute(actor.tenant_id, actor.name)
