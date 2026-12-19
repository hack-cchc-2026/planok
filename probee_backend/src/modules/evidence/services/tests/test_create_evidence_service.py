from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.service_unavailable_exception import ServiceUnavailableException
from src.modules.evidence.services.create_evidence_service import CreateEvidenceService
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.flag_enum import Flag
from src.shared.enums.result_enum import Result
from src.shared.helpers.evidence.compute_dhash_helper import compute_dhash
from src.shared.helpers.evidence.compute_sha256_helper import compute_sha256
from src.shared.helpers.evidence.tests.evidence_support import (
    CENTER_LAT,
    CENTER_LON,
    build_noise_image_bytes,
    build_uploaded_photo,
)
from src.core.guards.tests.role_headers_support import principal_for
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema

ACTOR = principal_for("auditor", "Nico")
CRITERIA = ["Fijas", "Sin daño"]
PROJECT_ID = "auditorium"


def build_work_item_model() -> SimpleNamespace:
    return SimpleNamespace(
        id="P04",
        zone_id="z-stalls",
        name="Luminarias de platea",
        weight_bp=700,
        planned_date=datetime(2026, 12, 16).date(),
        criteria=CRITERIA,
    )


def build_project_model(status: str = "activo") -> SimpleNamespace:
    return SimpleNamespace(
        id="auditorium",
        name="Auditorio",
        status=status,
        cutoff_date=datetime(2026, 12, 18).date(),
        address=None,
        start_date=None,
        end_date=None,
        owner_name=None,
        contractor_name=None,
        contract_mode=None,
        retention_pct=None,
        currency=None,
        uf_value=None,
        vat_pct=None,
        overhead_pct=None,
        profit_pct=None,
        geofence_lat=CENTER_LAT,
        geofence_lon=CENTER_LON,
        geofence_radius_m=150.0,
    )


def build_existing_photo_model(content: bytes, captured_at: datetime) -> SimpleNamespace:
    return SimpleNamespace(
        url="/api/photos/previous.jpg",
        hash=compute_sha256(content),
        perceptual_hash=compute_dhash(content),
        lat=CENTER_LAT,
        lon=CENTER_LON,
        captured_at=captured_at,
    )


def build_service(
    work_item: SimpleNamespace | None = None,
    existing_photos: list[SimpleNamespace] | None = None,
    storage_error: Exception | None = None,
    project_status: str = "activo",
):
    find_work_item_by_id_repository = AsyncMock()
    find_work_item_by_id_repository.execute.return_value = work_item or build_work_item_model()

    find_project_repository = AsyncMock()
    find_project_repository.execute.return_value = build_project_model(project_status)

    list_photos_repository = AsyncMock()
    list_photos_repository.execute.return_value = existing_photos or []

    create_evidence_repository = AsyncMock()
    save_photo_service = AsyncMock()

    if storage_error is not None:
        save_photo_service.execute.side_effect = storage_error

    service = CreateEvidenceService(
        find_work_item_by_id_repository,
        find_project_repository,
        list_photos_repository,
        create_evidence_repository,
        save_photo_service,
    )

    return service, create_evidence_repository, save_photo_service


def build_upload(photos, criteria_met=None, result=Result.COMPLIES, comment="  Todo bien  "):
    return EvidenceUploadSchema(
        work_item_id="P04",
        result=result,
        criteria_met=CRITERIA if criteria_met is None else criteria_met,
        comment=comment,
        photos=photos,
    )


class TestCreateEvidenceService:
    @pytest.mark.unit
    async def test_an_archived_project_does_not_take_new_evidences(self):
        service, create_repository, save_service = build_service(project_status="archivado")

        with pytest.raises(ConflictException) as error:
            await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(build_noise_image_bytes(21))]))

        assert "archivado" in error.value.message
        save_service.execute.assert_not_awaited()
        create_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_creates_a_pending_evidence_without_flags(self):
        service, create_repository, save_service = build_service()
        content = build_noise_image_bytes(21)

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(content)]))

        assert evidence.status == EvidenceStatus.PENDING
        assert evidence.flags == []
        assert evidence.auditor == "Nico"
        assert evidence.comment == "Todo bien"
        assert evidence.photos[0].hash == compute_sha256(content)
        save_service.execute.assert_awaited_once()
        create_repository.execute.assert_awaited_once_with(ACTOR.tenant_id, PROJECT_ID, evidence)

    @pytest.mark.unit
    async def test_a_partial_payment_project_keeps_the_progress_percentage(self):
        service, _, _ = build_service()
        service.find_project_repository.execute.return_value.payment_mode = "parcial"
        upload = build_upload([build_uploaded_photo(build_noise_image_bytes(21))]).model_copy(update={"progress_pct": 40})

        evidence = await service.execute(ACTOR, PROJECT_ID, upload)

        assert evidence.progress_pct == 40

    @pytest.mark.unit
    async def test_in_a_partial_payment_project_the_progress_percentage_is_optional(self):
        service, _, _ = build_service()
        service.find_project_repository.execute.return_value.payment_mode = "parcial"

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(build_noise_image_bytes(21))]))

        assert evidence.progress_pct is None

    @pytest.mark.unit
    async def test_a_progress_percentage_over_100_is_rejected(self):
        service, create_repository, _ = build_service()
        service.find_project_repository.execute.return_value.payment_mode = "parcial"
        upload = build_upload([build_uploaded_photo(build_noise_image_bytes(21))]).model_copy(update={"progress_pct": 140})

        with pytest.raises(BadRequestException) as error:
            await service.execute(ACTOR, PROJECT_ID, upload)

        assert error.value.field == "progressPct"
        create_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_a_milestone_project_ignores_the_progress_percentage(self):
        service, _, _ = build_service()
        upload = build_upload([build_uploaded_photo(build_noise_image_bytes(21))]).model_copy(update={"progress_pct": 40})

        evidence = await service.execute(ACTOR, PROJECT_ID, upload)

        assert evidence.progress_pct is None

    @pytest.mark.unit
    async def test_t7_the_same_photo_in_another_work_item_is_repeated(self):
        content = build_noise_image_bytes(22)
        earlier = datetime.now(timezone.utc) - timedelta(hours=2)
        service, _, _ = build_service(existing_photos=[build_existing_photo_model(content, earlier)])

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(content)]))

        assert evidence.flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    async def test_a_recompressed_copy_is_repeated_by_perceptual_hash(self):
        original = build_noise_image_bytes(23, size=64)
        earlier = datetime.now(timezone.utc) - timedelta(hours=2)
        service, _, _ = build_service(existing_photos=[build_existing_photo_model(original, earlier)])
        copy_with_other_bytes = build_noise_image_bytes(23, image_format="PNG", size=64)

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(copy_with_other_bytes)]))

        assert evidence.photos[0].hash != compute_sha256(original)
        assert evidence.flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    async def test_t8_missing_location_is_saved_with_no_location_flag(self):
        service, create_repository, _ = build_service()

        evidence = await service.execute(
            ACTOR,
            PROJECT_ID,
            build_upload([build_uploaded_photo(build_noise_image_bytes(24), lat=None, lon=None)]),
        )

        assert evidence.flags == [Flag.NO_LOCATION]
        create_repository.execute.assert_awaited_once()

    @pytest.mark.unit
    async def test_a_photo_far_from_the_site_is_out_of_zone(self):
        service, _, _ = build_service()
        photo = build_uploaded_photo(build_noise_image_bytes(25), lat=CENTER_LAT + 0.018)

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([photo]))

        assert evidence.flags == [Flag.OUT_OF_ZONE]

    @pytest.mark.unit
    async def test_a_photo_captured_days_before_is_stale(self):
        service, _, _ = build_service()
        captured_at = datetime.now(timezone.utc) - timedelta(days=6)
        photo = build_uploaded_photo(build_noise_image_bytes(26), captured_at=captured_at)

        evidence = await service.execute(ACTOR, PROJECT_ID, build_upload([photo]))

        assert evidence.flags == [Flag.STALE_PHOTO]

    @pytest.mark.unit
    async def test_accepts_up_to_three_photos_and_keeps_their_order(self):
        service, _, save_service = build_service()
        contents = [build_noise_image_bytes(seed) for seed in (31, 32, 33)]

        evidence = await service.execute(
            ACTOR,
            PROJECT_ID,
            build_upload([build_uploaded_photo(content) for content in contents]),
        )

        assert [photo.hash for photo in evidence.photos] == [compute_sha256(content) for content in contents]
        assert save_service.execute.await_count == 3

    @pytest.mark.unit
    @pytest.mark.parametrize("photo_count", [0, 4])
    async def test_rejects_a_wrong_number_of_photos(self, photo_count: int):
        service, create_repository, _ = build_service()
        photos = [build_uploaded_photo(build_noise_image_bytes(40 + index)) for index in range(photo_count)]

        with pytest.raises(BadRequestException) as error:
            await service.execute(ACTOR, PROJECT_ID, build_upload(photos))

        assert error.value.field == "photos"
        create_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_rejects_an_unknown_work_item(self):
        service, create_repository, _ = build_service()
        service.find_work_item_by_id_repository.execute.return_value = None

        with pytest.raises(BadRequestException) as error:
            await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(build_noise_image_bytes(50))]))

        assert error.value.field == "workItemId"
        create_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_rejects_criteria_that_do_not_belong_to_the_work_item(self):
        service, _, _ = build_service()

        with pytest.raises(BadRequestException) as error:
            await service.execute(
                ACTOR,
                PROJECT_ID,
                build_upload([build_uploaded_photo(build_noise_image_bytes(51))], criteria_met=["Inventado"]),
            )

        assert error.value.field == "criteriaMet"

    @pytest.mark.unit
    async def test_does_not_save_anything_when_a_photo_hash_does_not_match(self):
        service, create_repository, save_service = build_service()
        photos = [
            build_uploaded_photo(build_noise_image_bytes(52)),
            build_uploaded_photo(build_noise_image_bytes(53), declared_hash="0" * 64),
        ]

        with pytest.raises(BadRequestException):
            await service.execute(ACTOR, PROJECT_ID, build_upload(photos))

        save_service.execute.assert_not_awaited()
        create_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_does_not_create_the_evidence_when_the_storage_fails(self):
        service, create_repository, _ = build_service(storage_error=RuntimeError("boom"))

        with pytest.raises(ServiceUnavailableException):
            await service.execute(ACTOR, PROJECT_ID, build_upload([build_uploaded_photo(build_noise_image_bytes(54))]))

        create_repository.execute.assert_not_awaited()
