from datetime import date, datetime, timezone

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.photo_schema import PhotoSchema
from src.shared.schemas.work_item_schema import WorkItemSchema

CENTER_LAT = -33.4489
CENTER_LON = -70.6693
GEOFENCE = GeofenceSchema(lat=CENTER_LAT, lon=CENTER_LON, radius_m=150)
TODAY = date(2026, 12, 18)


def build_instant(day: int, hour: int = 12) -> datetime:
    return datetime(2026, 12, day, hour, 0, tzinfo=timezone.utc)


def build_work_item(
    work_item_id: str = "P01",
    weight: int = 1000,
    planned_date: date = date(2026, 12, 10),
) -> WorkItemSchema:
    return WorkItemSchema(
        id=work_item_id,
        zone_id="z-1",
        name=f"Work item {work_item_id}",
        weight_bp=weight,
        planned_date=planned_date,
        criteria=["One", "Two"],
    )


def build_photo(
    photo_hash: str = "aa",
    captured_at: datetime | None = None,
    lat: float | None = CENTER_LAT,
    lon: float | None = CENTER_LON,
    perceptual_hash: str | None = None,
) -> PhotoSchema:
    return PhotoSchema(
        url="/photo.jpg",
        hash=photo_hash,
        perceptual_hash=perceptual_hash,
        lat=lat,
        lon=lon,
        captured_at=captured_at or build_instant(17),
    )


def build_evidence(
    evidence_id: str = "E1",
    work_item_id: str = "P01",
    status: EvidenceStatus = EvidenceStatus.VERIFIED,
    result: Result = Result.COMPLIES,
    photos: list[PhotoSchema] | None = None,
    reviewed_at: datetime | None = None,
) -> EvidenceSchema:
    return EvidenceSchema(
        id=evidence_id,
        work_item_id=work_item_id,
        auditor="Nico",
        photos=photos or [build_photo(photo_hash=evidence_id)],
        result=result,
        criteria_met=[],
        comment="",
        flags=[],
        status=status,
        registered_at=build_instant(17),
        reviewed_at=reviewed_at,
    )
