from datetime import date, datetime, timezone
from types import SimpleNamespace

from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


def build_project_model(**overrides) -> SimpleNamespace:
    """Proyecto como lo entrega el repositorio (fila de projects), con los datos de la semilla."""
    seed_project = load_seed_data().project
    values = {
        "tenant_id": "tenant-1",
        "id": seed_project.id,
        "name": seed_project.name,
        "status": ProjectStatus.ACTIVE.value,
        "cutoff_date": seed_project.cutoff_date,
        "address": None,
        "start_date": None,
        "end_date": None,
        "geofence_lat": seed_project.geofence.lat,
        "geofence_lon": seed_project.geofence.lon,
        "geofence_radius_m": seed_project.geofence.radius_m,
        "created_at": datetime(2026, 12, 1, tzinfo=timezone.utc),
        "created_by": None,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


SEED_CUTOFF_DATE = date(2026, 12, 18)
