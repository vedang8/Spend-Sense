
import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.common.exceptions.app_exception import AppException
from app.schemas.vms import ErrorDetail, ErrorResponse
from slowapi.errors import RateLimitExceeded

logger = logging.getLogger(__name__)

def register_exception_handlers(app: FastAPI) -> None:

    # Custom application exceptions
    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException,
    ):
        response = ErrorResponse(
            message=exc.message,
            error=ErrorDetail(code=exc.code, details=exc.details),
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=response.model_dump(mode="json"),
        )

    # FastAPI / HTTP exceptions
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException,
    ):
        response = ErrorResponse(
            message=str(exc.detail),
            error=ErrorDetail(code="http_error"),
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=response.model_dump(mode="json"),
            headers=exc.headers,
        )

    # Request validation exceptions
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        errors = [
            {
                "field": ".".join(str(part) for part in error["loc"]),
                "message": error["msg"],
            }
            for error in exc.errors()
        ]

        response = ErrorResponse(
            message="Request validation failed",
            error=ErrorDetail(code="validation_error", details=errors),
        )

        return JSONResponse(
            status_code=422,
            content=response.model_dump(mode="json"),
        )

    # Unexpected exceptions
    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception,
    ):
        logger.exception("Unexpected application error")

        response = ErrorResponse(
            message="An unexpected error occurred",
            error=ErrorDetail(code="internal_server_error"),
        )

        return JSONResponse(
            status_code=500,
            content=response.model_dump(mode="json"),
        )

    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_exception_handler(
        request: Request,
        exc: RateLimitExceeded,
    ) -> JSONResponse:

        response = ErrorResponse(
            message="Rate limit exceeded. Please try again later.",
            error=ErrorDetail(
                code="rate_limit_exceeded",
                details={
                    "limit": str(exc.detail),
                },
            ),
        )

        return JSONResponse(
            status_code=429,
            content=response.model_dump(mode="json"),
        )

