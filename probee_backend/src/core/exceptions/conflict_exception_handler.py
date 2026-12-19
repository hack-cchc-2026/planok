from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.conflict_exception import ConflictException


async def conflict_exception_handler(
    request: Request,
    exception: ConflictException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"error": exception.message},
    )
