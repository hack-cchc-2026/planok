from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_roles_guard import require_roles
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
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema
from src.shared.schemas.report_schema import ReportSchema

router = APIRouter(tags=["report"])


@router.get(
    "/report",
    response_model=ReportSchema,
    status_code=status.HTTP_200_OK,
)
async def get_report(
    actor: ActorSchema = Depends(require_roles(Role.REVIEWER, Role.CLIENT)),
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
    return await get_report_service.execute(actor.name)
