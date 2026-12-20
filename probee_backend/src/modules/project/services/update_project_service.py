from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.clients.geocoding_client import GeocodingClient, get_geocoding_client
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.shared.constants.payment_constants import PAYMENT_MODE_LOCKED_MESSAGE
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.locate_project_helper import (
    ACTIVATE_WITHOUT_LOCATION_MESSAGE,
    ADDRESS_NOT_FOUND_MESSAGE,
    GEOFENCE_SOURCE_MANUAL,
    is_geofence_set,
    locate_project_from_address,
)
from src.shared.helpers.project.normalize_project_address_helper import normalize_project_address
from src.shared.helpers.rules.recalculate_location_flags_helper import recalculate_location_flags
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.helpers.project.validate_geofence_helper import validate_geofence
from src.shared.helpers.project.validate_project_dates_helper import validate_project_dates
from src.shared.schemas.project_command_schemas import UpdateProjectSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


STATUS_CHANGE_FORBIDDEN_MESSAGES = {
    ProjectStatus.ACTIVE: "Solo quien aprueba el plan puede activar un proyecto",
    ProjectStatus.ARCHIVED: "Solo quien aprueba el plan puede archivar un proyecto",
    ProjectStatus.DRAFT: "Solo quien aprueba el plan puede devolver un proyecto a borrador",
}


class UpdateProjectService:
    """Cambia nombre, dirección, fechas, geocerca, estado o modo de pago. Cambiar el estado (activar,
    archivar o volver a borrador) exige plan:approve. El modo de pago exige budget:write y se fija
    con el primer estado de pago."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        save_project_repository: SaveProjectRepository,
        list_payment_statements_repository: ListPaymentStatementsRepository,
        list_evidences_repository: ListEvidencesRepository | None = None,
        geocoder: GeocodingClient | None = None,
    ):
        self.find_project_repository = find_project_repository
        self.save_project_repository = save_project_repository
        self.list_payment_statements_repository = list_payment_statements_repository
        # Con él se recalculan las banderas de ubicación de las evidencias cuando cambia la geocerca.
        self.list_evidences_repository = list_evidences_repository
        self.geocoder = geocoder or get_geocoding_client()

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
        previous_geofence = (project.geofence_lat, project.geofence_lon, project.geofence_radius_m)
        is_activating = False

        if "status" in changes and request.status is not None and request.status.value != project.status:
            if not principal.has_permission(Module.PLAN, PermissionAction.APPROVE):
                raise ForbiddenException(STATUS_CHANGE_FORBIDDEN_MESSAGES[request.status])
            is_activating = request.status == ProjectStatus.ACTIVE
            project.status = request.status.value

        if "name" in changes:
            name = (request.name or "").strip()
            if not name:
                raise BadRequestException("Escribe el nombre del proyecto", "name")
            project.name = name

        if "address" in changes:
            new_address = normalize_project_address(request.address)
            if new_address != project.address or not is_geofence_set(project.geofence_lat, project.geofence_lon):
                project.address = new_address
                located = await locate_project_from_address(project, self.geocoder)
                # Un proyecto activo no puede quedar sin ubicar: sus evidencias dejarían de compararse con la obra.
                if not located and project.status == ProjectStatus.ACTIVE.value:
                    raise BadRequestException(ADDRESS_NOT_FOUND_MESSAGE, "address")

        if "start_date" in changes:
            project.start_date = request.start_date

        if "end_date" in changes:
            project.end_date = request.end_date

        validate_project_dates(project.start_date, project.end_date)

        if "cutoff_date" in changes:
            project.cutoff_date = request.cutoff_date

        if "geofence" in changes:
            if request.geofence is None:
                raise BadRequestException("La geocerca no puede quedar vacía", "geofence")
            validate_geofence(request.geofence)
            project.geofence_lat = request.geofence.lat
            project.geofence_lon = request.geofence.lon
            project.geofence_radius_m = request.geofence.radius_m
            project.geofence_source = GEOFENCE_SOURCE_MANUAL
            project.geofence_label = None

        if "payment_mode" in changes and request.payment_mode is not None:
            await self._change_payment_mode(principal, project, request.payment_mode.value)

        if is_activating and not is_geofence_set(project.geofence_lat, project.geofence_lon):
            raise BadRequestException(ACTIVATE_WITHOUT_LOCATION_MESSAGE, "address")

        if (project.geofence_lat, project.geofence_lon, project.geofence_radius_m) != previous_geofence:
            await self._recalculate_location_flags(principal.tenant_id, project)

        saved_project = await self.save_project_repository.execute(project)
        return build_project_schema(saved_project)


    async def _recalculate_location_flags(self, tenant_id: str, project) -> None:
        """Las banderas se calculan al registrar; si la obra se ubica o cambia de lugar, se rehacen las de ubicación."""
        if self.list_evidences_repository is None:
            return
        geofence = GeofenceSchema(lat=project.geofence_lat, lon=project.geofence_lon, radius_m=project.geofence_radius_m)
        for evidence in await self.list_evidences_repository.execute(tenant_id, project.id):
            points = [(photo.lat, photo.lon) for photo in evidence.photos]
            evidence.flags = recalculate_location_flags(list(evidence.flags or []), points, geofence)

    async def _change_payment_mode(self, principal: TenantPrincipalSchema, project, payment_mode: str) -> None:
        if payment_mode == project.payment_mode:
            return
        if not principal.has_permission(Module.BUDGET, PermissionAction.WRITE):
            raise ForbiddenException("Solo quien prepara los estados de pago puede cambiar el modo de pago")
        if await self.list_payment_statements_repository.execute(principal.tenant_id, project.id):
            raise ConflictException(PAYMENT_MODE_LOCKED_MESSAGE)
        project.payment_mode = payment_mode
