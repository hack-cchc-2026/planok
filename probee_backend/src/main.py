from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

import src.core.model_registry  # noqa: F401
from src.core.config import settings
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.bad_request_exception_handler import (
    bad_request_exception_handler,
)
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.conflict_exception_handler import conflict_exception_handler
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.core.exceptions.request_validation_exception_handler import (
    request_validation_exception_handler,
)
from src.core.exceptions.service_unavailable_exception import (
    ServiceUnavailableException,
)
from src.core.exceptions.service_unavailable_exception_handler import (
    service_unavailable_exception_handler,
)
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import (
    unauthorized_exception_handler,
)
from src.core.lifespan import lifespan
from src.core.middlewares.activity_log_middleware import ActivityLogMiddleware
from src.router import api_router, public_router


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(ActivityLogMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.add_exception_handler(ConflictException, conflict_exception_handler)
    app.add_exception_handler(BadRequestException, bad_request_exception_handler)
    app.add_exception_handler(
        ServiceUnavailableException, service_unavailable_exception_handler
    )
    app.add_exception_handler(RequestValidationError, request_validation_exception_handler)

    app.include_router(api_router, prefix=settings.api_prefix)
    app.include_router(public_router)

    return app


app = create_app()
