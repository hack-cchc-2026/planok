from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.validate_geofence_helper import validate_geofence
from src.shared.schemas.project_command_schemas import UpdateProjectSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class UpdateProjectService:
    """Cambia nombre, fecha de corte, geocerca o estado. Pasar a activo exige plan:approve."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        save_project_repository: SaveProjectRepository,
    ):
        self.find_project_repository = find_project_repository
        self.save_project_repository = save_project_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        request: UpdateProjectSchema,
    ) -> ProjectSchema:
        project = await self.find_project_repository.execute(principal.tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        changes = request.model_fields_set

        if "status" in changes and request.status is not None and request.status.value != project.status:
            if request.status == ProjectStatus.ACTIVE and not principal.has_permission(
                Module.PLAN, PermissionAction.APPROVE
            ):
                raise ForbiddenException("Solo quien aprueba el plan puede activar un proyecto")
            project.status = request.status.value

        if "name" in changes:
            name = (request.name or "").strip()
            if not name:
                raise BadRequestException("Escribe el nombre del proyecto", "name")
            project.name = name

        if "cutoff_date" in changes:
            project.cutoff_date = request.cutoff_date

        if "geofence" in changes:
            if request.geofence is None:
                raise BadRequestException("La geocerca no puede quedar vacía", "geofence")
            validate_geofence(request.geofence)
            project.geofence_lat = request.geofence.lat
            project.geofence_lon = request.geofence.lon
            project.geofence_radius_m = request.geofence.radius_m

        saved_project = await self.save_project_repository.execute(project)
        return build_project_schema(saved_project)

