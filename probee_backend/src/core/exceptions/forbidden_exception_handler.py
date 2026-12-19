from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.forbidden_exception import ForbiddenException


async def forbidden_exception_handler(
    request: Request,
    exception: ForbiddenException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"error": exception.message},
    )
