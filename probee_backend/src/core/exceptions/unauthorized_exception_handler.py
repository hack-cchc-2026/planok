from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.unauthorized_exception import UnauthorizedException


async def unauthorized_exception_handler(
    request: Request,
    exception: UnauthorizedException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"error": exception.message},
    )
