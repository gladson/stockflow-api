"""Global exception handler — translates domain exceptions to HTTP responses."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from inventory.domain.exceptions.domain_exceptions import (
    DomainException,
    NotFoundException,
    ValidationException,
)
from inventory.domain.exceptions.stock_exceptions import (
    InsufficientStockException,
    ProductInactiveException,
)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI app."""

    @app.exception_handler(DomainException)
    async def domain_exception_handler(request: Request, exc: DomainException):
        status = 400
        if isinstance(exc, NotFoundException):
            status = 404
        elif isinstance(exc, ValidationException):
            status = 422
        elif isinstance(exc, InsufficientStockException):
            status = 409
        elif isinstance(exc, ProductInactiveException):
            status = 400
        return JSONResponse(
            status_code=status,
            content={"detail": exc.message},
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error."},
        )
