"""Descarga un archivo que un cliente MCP entrega por URL (por ejemplo, ChatGPT con openai/fileParams).

La URL viene de afuera, así que se valida antes de pedirla: solo https, solo hosts con IP pública
(sin localhost, redes privadas ni metadatos de la nube), sin credenciales en la URL, con tiempo y
tamaño máximos, y revisando cada redirección con las mismas reglas.
"""

import asyncio
import ipaddress
import logging
import socket
from urllib.parse import urljoin, urlparse

import httpx

logger = logging.getLogger(__name__)

DOWNLOAD_TIMEOUT = httpx.Timeout(60.0, connect=10.0)
MAX_REDIRECTS = 3


class RemoteFileError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


async def _check_public_https(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise RemoteFileError("La URL del archivo debe ser https")
    if parsed.username or parsed.password:
        raise RemoteFileError("La URL del archivo no puede llevar usuario ni contraseña")
    try:
        infos = await asyncio.to_thread(socket.getaddrinfo, parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
    except socket.gaierror as error:
        raise RemoteFileError("No se pudo resolver el servidor del archivo") from error
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if not address.is_global or address.is_multicast:
            raise RemoteFileError("La URL del archivo apunta a una red no permitida")


async def download_remote_file(url: str, max_bytes: int) -> bytes:
    """Descarga hasta max_bytes. Lanza RemoteFileError con un mensaje legible si algo falla."""
    current = url
    async with httpx.AsyncClient(timeout=DOWNLOAD_TIMEOUT, follow_redirects=False) as client:
        for _ in range(MAX_REDIRECTS + 1):
            await _check_public_https(current)
            try:
                async with client.stream("GET", current) as response:
                    if response.is_redirect:
                        location = response.headers.get("location")
                        if not location:
                            raise RemoteFileError("El servidor del archivo respondió una redirección sin destino")
                        current = urljoin(current, location)
                        continue
                    if response.status_code in (401, 403, 404, 410):
                        raise RemoteFileError("El enlace del archivo venció o no es accesible. Vuelve a adjuntar el archivo")
                    if response.status_code >= 400:
                        raise RemoteFileError(f"No se pudo descargar el archivo (HTTP {response.status_code})")
                    declared = response.headers.get("content-length")
                    if declared and declared.isdigit() and int(declared) > max_bytes:
                        raise RemoteFileError("El archivo es demasiado grande")
                    chunks: list[bytes] = []
                    total = 0
                    async for chunk in response.aiter_bytes():
                        total += len(chunk)
                        if total > max_bytes:
                            raise RemoteFileError("El archivo es demasiado grande")
                        chunks.append(chunk)
                    return b"".join(chunks)
            except httpx.TimeoutException as error:
                raise RemoteFileError("La descarga del archivo tardó demasiado. Intenta con un archivo más liviano") from error
            except httpx.HTTPError as error:
                logger.error("Remote file download failed: error_type=%s", type(error).__name__)
                raise RemoteFileError("No se pudo descargar el archivo") from error
    raise RemoteFileError("Demasiadas redirecciones al descargar el archivo")
