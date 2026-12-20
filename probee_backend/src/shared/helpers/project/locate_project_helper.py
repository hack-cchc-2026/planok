from src.core.clients.geocoding_client import GeocodingClient
from src.modules.project.models.project_model import Project

GEOFENCE_SOURCE_ADDRESS = "address"
GEOFENCE_SOURCE_MANUAL = "manual"
ADDRESS_NOT_FOUND_MESSAGE = (
    "No pudimos ubicar esa dirección con precisión de calle. Escríbela con calle, número y comuna (por ejemplo, "
    "«Av. Apoquindo 3000, Las Condes»)."
)
ACTIVATE_WITHOUT_LOCATION_MESSAGE = (
    "Para activar el proyecto hay que ubicar la obra: ingresa su dirección con calle, número y comuna."
)


def is_geofence_set(lat: float | None, lon: float | None) -> bool:
    """Un centro en (0, 0) significa que la obra aún no está ubicada."""
    return lat is not None and lon is not None and not (lat == 0 and lon == 0)


def clear_project_location(project: Project) -> None:
    project.geofence_lat = 0.0
    project.geofence_lon = 0.0
    project.geofence_source = None
    project.geofence_label = None


async def locate_project_from_address(project: Project, geocoder: GeocodingClient) -> bool:
    """Ubica la obra desde su dirección: centra ahí la geocerca y conserva el radio. Sin dirección o si no se
    encuentra, la obra queda sin ubicar. Devuelve si quedó ubicada."""
    if not project.address:
        clear_project_location(project)
        return False
    located = await geocoder.geocode(project.address)
    if located is None:
        clear_project_location(project)
        return False
    project.geofence_lat = located.lat
    project.geofence_lon = located.lon
    project.geofence_source = GEOFENCE_SOURCE_ADDRESS
    project.geofence_label = located.label
    return True
