from datetime import datetime
from uuid import uuid4

from src.core.exceptions.bad_request_exception import BadRequestException
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.shared.constants.project_constants import DEFAULT_GEOFENCE_RADIUS_M
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.normalize_project_address_helper import normalize_project_address
from src.shared.helpers.project.validate_project_dates_helper import validate_project_dates
from src.shared.schemas.project_command_schemas import CreateProjectSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class CreateProjectService:
    """Crea un proyecto en borrador. La geocerca y la fecha de corte se completan después (PATCH)."""

    def __init__(self, save_project_repository: SaveProjectRepository):
        self.save_project_repository = save_project_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        request: CreateProjectSchema,
        now: datetime,
    ) -> ProjectSchema:
        name = request.name.strip()
        if not name:
            raise BadRequestException("Escribe el nombre del proyecto", "name")
        validate_project_dates(request.start_date, request.end_date)

        project = await self.save_project_repository.execute(
            Project(
                tenant_id=principal.tenant_id,
                id=str(uuid4()),
                name=name,
                status=ProjectStatus.DRAFT.value,
                cutoff_date=None,
                address=normalize_project_address(request.address),
                start_date=request.start_date,
                end_date=request.end_date,
                geofence_lat=0.0,
                geofence_lon=0.0,
                geofence_radius_m=DEFAULT_GEOFENCE_RADIUS_M,
                created_at=now,
                created_by=principal.user_id,
            )
        )
        return build_project_schema(project)
