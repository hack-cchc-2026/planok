from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions.not_found_exception import NotFoundException


async def not_found_exception_handler(
    request: Request,
    exception: NotFoundException,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": exception.message},
    )
