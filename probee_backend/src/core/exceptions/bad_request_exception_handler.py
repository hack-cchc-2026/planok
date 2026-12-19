from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.bad_request_exception import BadRequestException


async def bad_request_exception_handler(
    request: Request,
    exception: BadRequestException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": exception.message, "field": exception.field},
    )
