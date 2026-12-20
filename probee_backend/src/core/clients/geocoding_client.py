"""Ubica una dirección (latitud y longitud) para fijar la geocerca de un proyecto.

Usa Nominatim (OpenStreetMap). Su política de uso pide identificarse con un User-Agent propio y no hacer más
de una consulta por segundo: aquí solo se consulta al crear, editar o importar la dirección de un proyecto.
Si no encuentra la dirección o el servicio falla, devuelve None y el proyecto queda sin ubicar.
"""

import logging
from dataclasses import dataclass
from typing import Protocol

import httpx

from src.core.config import settings

logger = logging.getLogger(__name__)

GEOCODING_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
MAX_LABEL_LENGTH = 300
# place_rank de Nominatim: 26 es una calle y 30 un número. Una comuna o una ciudad (16 o menos) queda a kilómetros
# de la obra, y con una geocerca de 150 m marcaría todo fuera de zona: esas respuestas no se aceptan.
MIN_PLACE_RANK = 26


@dataclass(frozen=True)
class GeocodedAddress:
    lat: float
    lon: float
    label: str


class GeocodingClient(Protocol):
    async def geocode(self, address: str) -> GeocodedAddress | None: ...


class NominatimGeocodingClient:
    def __init__(self, base_url: str, user_agent: str, country_codes: str):
        self.base_url = base_url.rstrip("/")
        self.user_agent = user_agent
        self.country_codes = country_codes

    async def geocode(self, address: str) -> GeocodedAddress | None:
        params = {"q": address, "format": "jsonv2", "limit": 1, "addressdetails": 0}
        if self.country_codes:
            params["countrycodes"] = self.country_codes
        try:
            async with httpx.AsyncClient(timeout=GEOCODING_TIMEOUT) as client:
                response = await client.get(
                    f"{self.base_url}/search",
                    params=params,
                    headers={"User-Agent": self.user_agent, "Accept-Language": "es"},
                )
            response.raise_for_status()
            results = response.json()
        except (httpx.HTTPError, ValueError) as error:
            logger.warning("Geocoding failed: error_type=%s", type(error).__name__)
            return None
        if not isinstance(results, list) or not results:
            return None
        first = results[0]
        try:
            if int(first.get("place_rank", 0)) < MIN_PLACE_RANK:
                logger.info("Geocoding too coarse: place_rank=%s", first.get("place_rank"))
                return None
        except (TypeError, ValueError):
            return None
        try:
            lat, lon = float(first["lat"]), float(first["lon"])
        except (KeyError, TypeError, ValueError):
            return None
        if not (-90 <= lat <= 90 and -180 <= lon <= 180) or (lat == 0 and lon == 0):
            return None
        return GeocodedAddress(lat=lat, lon=lon, label=str(first.get("display_name") or address)[:MAX_LABEL_LENGTH])


class DisabledGeocodingClient:
    async def geocode(self, address: str) -> GeocodedAddress | None:
        return None


_geocoding_client: GeocodingClient | None = None


def get_geocoding_client() -> GeocodingClient:
    global _geocoding_client
    if _geocoding_client is None:
        if settings.geocoder_url:
            _geocoding_client = NominatimGeocodingClient(
                settings.geocoder_url,
                settings.geocoder_user_agent or f"Probee/{settings.app_version} (+{settings.public_base})",
                settings.geocoder_country_codes,
            )
        else:
            _geocoding_client = DisabledGeocodingClient()
    return _geocoding_client


def set_geocoding_client(client: GeocodingClient | None) -> None:
    """Permite reemplazar el geocodificador en pruebas."""
    global _geocoding_client
    _geocoding_client = client
