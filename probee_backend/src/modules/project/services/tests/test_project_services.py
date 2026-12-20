from datetime import date, datetime, timezone
from unittest.mock import AsyncMock

import pytest

from src.core.clients.geocoding_client import GeocodedAddress
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.services.create_project_service import CreateProjectService
from src.modules.project.services.list_projects_service import ListProjectsService
from src.modules.project.services.resolve_default_project_service import ResolveDefaultProjectService
from src.modules.project.services.update_project_service import UpdateProjectService
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.tests.project_support import build_project_model
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data
from src.shared.schemas.project_command_schemas import CreateProjectSchema, UpdateProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def build_principal(plan_actions: list[str]) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="user-1",
        tenant_id="tenant-1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Ana",
        email="ana@demo.probee.cl",
        enabled_modules=["plan"],
        permissions={"plan": plan_actions},
    )


def returning_saved() -> AsyncMock:
    repository = AsyncMock()
    repository.execute.side_effect = lambda project: project
    return repository


class FakeGeocoder:
    """Ubica cualquier dirección en un punto fijo, salvo las que dicen «no existe»."""

    async def geocode(self, address: str):
        if "no existe" in address.lower():
            return None
        return GeocodedAddress(lat=-33.4172, lon=-70.6064, label=f"{address}, Santiago, Chile")


def build_update_service(project, geocoder=None) -> tuple[UpdateProjectService, AsyncMock]:
    find_project_repository = AsyncMock()
    find_project_repository.execute.return_value = project
    save_project_repository = returning_saved()
    list_payment_statements_repository = AsyncMock()
    list_payment_statements_repository.execute.return_value = []
    return (
        UpdateProjectService(
            find_project_repository, save_project_repository, list_payment_statements_repository, geocoder=geocoder or FakeGeocoder()
        ),
        save_project_repository,
    )


class TestCreateProjectService:
    @pytest.mark.unit
    async def test_creates_a_draft_owned_by_the_tenant(self):
        save_project_repository = returning_saved()
        service = CreateProjectService(save_project_repository)

        project = await service.execute(build_principal(["read", "write"]), CreateProjectSchema(name="  Bodega  "), NOW)

        saved = save_project_repository.execute.await_args.args[0]
        assert (project.name, project.status, project.cutoff_date) == ("Bodega", ProjectStatus.DRAFT, None)
        assert (saved.tenant_id, saved.created_at, saved.created_by) == ("tenant-1", NOW, "user-1")
        assert len(saved.id) == 36

    @pytest.mark.unit
    async def test_keeps_the_address_and_planned_dates(self):
        save_project_repository = returning_saved()
        service = CreateProjectService(save_project_repository)

        project = await service.execute(
            build_principal(["write"]),
            CreateProjectSchema.model_validate({"name": "Teatro Norte", "address": " Av. Matta 123 ", "startDate": "2027-01-05", "endDate": "2027-06-30"}),
            NOW,
        )

        assert (project.address, project.start_date, project.end_date) == ("Av. Matta 123", date(2027, 1, 5), date(2027, 6, 30))

    @pytest.mark.unit
    async def test_an_end_date_before_the_start_is_a_bad_request(self):
        service = CreateProjectService(returning_saved())

        with pytest.raises(BadRequestException):
            await service.execute(
                build_principal(["write"]),
                CreateProjectSchema.model_validate({"name": "Teatro", "startDate": "2027-02-01", "endDate": "2027-01-31"}),
                NOW,
            )

    @pytest.mark.unit
    async def test_a_blank_name_is_a_bad_request(self):
        save_project_repository = returning_saved()

        with pytest.raises(BadRequestException):
            await CreateProjectService(save_project_repository).execute(
                build_principal(["write"]), CreateProjectSchema(name="   "), NOW
            )

        save_project_repository.execute.assert_not_awaited()


class TestUpdateProjectPaymentMode:
    @pytest.mark.unit
    async def test_needs_budget_write(self):
        service, save_project_repository = build_update_service(build_project_model())

        with pytest.raises(ForbiddenException):
            await service.execute(
                build_principal(["read", "write"]), "p1", UpdateProjectSchema(payment_mode=PaymentMode.PARTIAL)
            )

        save_project_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_a_payment_preparer_switches_to_partial_progress(self):
        service, _ = build_update_service(build_project_model())
        principal = build_principal(["read", "write"]).model_copy(
            update={"permissions": {"plan": ["read", "write"], "budget": ["read", "write"]}}
        )

        project = await service.execute(principal, "p1", UpdateProjectSchema(payment_mode=PaymentMode.PARTIAL))

        assert project.payment_mode == PaymentMode.PARTIAL

    @pytest.mark.unit
    async def test_is_locked_once_the_project_has_payment_statements(self):
        service, _ = build_update_service(build_project_model())
        service.list_payment_statements_repository.execute.return_value = [object()]
        principal = build_principal(["write"]).model_copy(update={"permissions": {"plan": ["write"], "budget": ["write"]}})

        with pytest.raises(ConflictException):
            await service.execute(principal, "p1", UpdateProjectSchema(payment_mode=PaymentMode.PARTIAL))


class TestUpdateProjectService:
    @pytest.mark.unit
    async def test_activating_requires_plan_approve(self):
        service, save_project_repository = build_update_service(build_project_model(status="borrador"))

        with pytest.raises(ForbiddenException):
            await service.execute(
                build_principal(["read", "write"]), "p1", UpdateProjectSchema(status=ProjectStatus.ACTIVE)
            )

        save_project_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_a_user_with_plan_approve_activates_the_project(self):
        service, _ = build_update_service(build_project_model(status="borrador"))

        project = await service.execute(
            build_principal(["read", "write", "approve"]), "p1", UpdateProjectSchema(status=ProjectStatus.ACTIVE)
        )

        assert project.status == ProjectStatus.ACTIVE

    @pytest.mark.unit
    async def test_archiving_needs_plan_approve(self):
        service, _ = build_update_service(build_project_model(status="activo"))

        with pytest.raises(ForbiddenException):
            await service.execute(build_principal(["write"]), "p1", UpdateProjectSchema(status=ProjectStatus.ARCHIVED))
        project = await service.execute(
            build_principal(["write", "approve"]), "p1", UpdateProjectSchema(status=ProjectStatus.ARCHIVED)
        )

        assert project.status == ProjectStatus.ARCHIVED

    @pytest.mark.unit
    async def test_updates_address_and_dates_and_rejects_an_end_before_the_start(self):
        service, _ = build_update_service(build_project_model())

        project = await service.execute(
            build_principal(["write"]),
            "p1",
            UpdateProjectSchema.model_validate({"address": "  Av. Matta 123 ", "startDate": "2027-01-05", "endDate": "2027-06-30"}),
        )

        assert (project.address, project.start_date, project.end_date) == ("Av. Matta 123", date(2027, 1, 5), date(2027, 6, 30))
        with pytest.raises(BadRequestException):
            await service.execute(build_principal(["write"]), "p1", UpdateProjectSchema.model_validate({"endDate": "2026-12-31"}))

    @pytest.mark.unit
    async def test_only_the_sent_fields_change_and_a_null_cutoff_date_clears_it(self):
        service, _ = build_update_service(build_project_model(cutoff_date=date(2026, 12, 18)))

        project = await service.execute(
            build_principal(["write"]),
            "p1",
            UpdateProjectSchema.model_validate({"cutoffDate": None, "geofence": {"lat": -33.4, "lon": -70.6, "radiusM": 200}}),
        )

        assert project.cutoff_date is None
        assert (project.geofence.lat, project.geofence.radius_m) == (-33.4, 200)
        assert project.name == "Auditorio (obra simulada)"

    @pytest.mark.unit
    async def test_sets_a_cutoff_date_and_a_new_name(self):
        service, _ = build_update_service(build_project_model(cutoff_date=None))

        project = await service.execute(
            build_principal(["write"]),
            "p1",
            UpdateProjectSchema.model_validate({"name": "Auditorio norte", "cutoffDate": "2027-01-15"}),
        )

        assert (project.name, project.cutoff_date) == ("Auditorio norte", date(2027, 1, 15))

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "geofence",
        [{"lat": 91, "lon": 0, "radiusM": 100}, {"lat": 0, "lon": 181, "radiusM": 100}, {"lat": 0, "lon": 0, "radiusM": 0}],
    )
    async def test_an_invalid_geofence_is_a_bad_request(self, geofence):
        service, save_project_repository = build_update_service(build_project_model())

        with pytest.raises(BadRequestException):
            await service.execute(build_principal(["write"]), "p1", UpdateProjectSchema.model_validate({"geofence": geofence}))

        save_project_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_a_missing_project_is_not_found(self):
        service, _ = build_update_service(None)

        with pytest.raises(NotFoundException):
            await service.execute(build_principal(["write"]), "x", UpdateProjectSchema(name="Otro"))


class TestListAndDefaultProject:
    @pytest.mark.unit
    async def test_lists_each_project_with_its_progress_and_work_item_count(self):
        seed = load_seed_data()
        list_projects_repository = AsyncMock()
        list_projects_repository.execute.return_value = [
            build_project_model(),
            build_project_model(id="p2", name="Bodega", status="borrador", cutoff_date=None, address="Ruta 5"),
        ]
        list_work_items_repository = AsyncMock()
        list_work_items_repository.execute.side_effect = lambda tenant_id, project_id: seed.work_items if project_id == "auditorium" else []
        list_evidences_repository = AsyncMock()
        list_evidences_repository.execute.side_effect = lambda tenant_id, project_id: seed.evidences if project_id == "auditorium" else []

        projects = await ListProjectsService(
            list_projects_repository, list_work_items_repository, list_evidences_repository
        ).execute("tenant-1", datetime(2026, 12, 19, 15, 0, tzinfo=timezone.utc))

        assert [project.model_dump(by_alias=True, mode="json") for project in projects] == [
            {
                "id": "auditorium", "name": "Auditorio (obra simulada)", "status": "activo", "cutoffDate": "2026-12-18",
                "address": None, "startDate": None, "endDate": None, "today": "2026-12-18",
                "workItemCount": 15, "actualProgress": 27.0, "plannedProgress": 59.0, "paymentMode": "hito",
                "hasGeofence": True, "geofenceSource": None, "geofenceLabel": None,
            },
            {
                "id": "p2", "name": "Bodega", "status": "borrador", "cutoffDate": None,
                "address": "Ruta 5", "startDate": None, "endDate": None, "today": "2026-12-19",
                "workItemCount": 0, "actualProgress": 0.0, "plannedProgress": 0.0, "paymentMode": "hito",
                "hasGeofence": True, "geofenceSource": None, "geofenceLabel": None,
            },
        ]

    @pytest.mark.unit
    async def test_without_an_active_project_the_default_is_not_found(self):
        list_projects_repository = AsyncMock()
        list_projects_repository.execute.return_value = [build_project_model(status="borrador")]

        with pytest.raises(NotFoundException):
            await ResolveDefaultProjectService(list_projects_repository).execute("tenant-1")
