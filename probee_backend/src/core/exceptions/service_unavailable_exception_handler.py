from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.service_unavailable_exception import ServiceUnavailableException


async def service_unavailable_exception_handler(
    request: Request,
    exception: ServiceUnavailableException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"error": exception.message},
    )
