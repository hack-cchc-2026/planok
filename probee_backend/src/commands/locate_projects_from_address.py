"""Ubica desde su dirección los proyectos que ya existen y recalcula las banderas de ubicación de sus evidencias.

Sirve para corregir proyectos creados antes de que la geocerca saliera de la dirección (centro en 0, 0 o puesto a
mano en otro lugar). Por defecto solo muestra lo que cambiaría; con --apply guarda los cambios.

Uso (dentro del contenedor del backend):
    python -m src.commands.locate_projects_from_address            # ver qué cambiaría
    python -m src.commands.locate_projects_from_address --apply    # guardar

Un proyecto cuya dirección no se encuentra con precisión de calle no se toca.
"""

import argparse
import asyncio
import time

from sqlalchemy import select

import src.core.model_registry  # noqa: F401
from src.core.clients.geocoding_client import get_geocoding_client
from src.core.database import async_session_factory
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.project.models.project_model import Project
from src.shared.helpers.project.locate_project_helper import GEOFENCE_SOURCE_ADDRESS
from src.shared.helpers.rules.calculate_haversine_distance_helper import calculate_haversine_distance
from src.shared.helpers.rules.recalculate_location_flags_helper import recalculate_location_flags
from src.shared.schemas.geofence_schema import GeofenceSchema

# Política de uso de Nominatim: como máximo una consulta por segundo.
SECONDS_BETWEEN_QUERIES = 1.1


async def run(apply: bool) -> None:
    geocoder = get_geocoding_client()
    async with async_session_factory() as session:
        projects = list((await session.execute(select(Project).order_by(Project.tenant_id, Project.created_at))).scalars().all())
        for index, project in enumerate(projects):
            if index:
                time.sleep(SECONDS_BETWEEN_QUERIES)
            if not project.address:
                print(f"- {project.name} [{project.status}]: sin dirección, no se toca")
                continue
            located = await geocoder.geocode(project.address)
            if located is None:
                print(f"- {project.name} [{project.status}]: «{project.address}» no se encontró con precisión de calle, no se toca")
                continue
            moved = round(calculate_haversine_distance(project.geofence_lat, project.geofence_lon, located.lat, located.lon))
            geofence = GeofenceSchema(lat=located.lat, lon=located.lon, radius_m=project.geofence_radius_m)
            evidences = await ListEvidencesRepository(session).execute(project.tenant_id, project.id)
            changed_flags = 0
            for evidence in evidences:
                new_flags = recalculate_location_flags(list(evidence.flags or []), [(p.lat, p.lon) for p in evidence.photos], geofence)
                if new_flags != list(evidence.flags or []):
                    changed_flags += 1
                    evidence.flags = new_flags
            print(
                f"- {project.name} [{project.status}]: ({project.geofence_lat}, {project.geofence_lon}) -> "
                f"({located.lat:.6f}, {located.lon:.6f}), se mueve {moved} m; {located.label}. "
                f"Evidencias con banderas distintas: {changed_flags} de {len(evidences)}"
            )
            project.geofence_lat = located.lat
            project.geofence_lon = located.lon
            project.geofence_source = GEOFENCE_SOURCE_ADDRESS
            project.geofence_label = located.label
        if apply:
            await session.commit()
            print("Cambios guardados.")
        else:
            await session.rollback()
            print("Solo vista previa: no se guardó nada. Usa --apply para guardar.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ubica los proyectos desde su dirección y recalcula sus banderas.")
    parser.add_argument("--apply", action="store_true", help="guardar los cambios (sin esto solo muestra la vista previa)")
    asyncio.run(run(parser.parse_args().apply))


if __name__ == "__main__":
    main()
