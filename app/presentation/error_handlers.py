"""Traduce errores de dominio y validación a respuestas HTTP uniformes."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.exceptions import (
    AppError,
    AuthenticationError,
    AuthorizationError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)

_STATUS = {
    NotFoundError: 404,
    ConflictError: 409,
    BusinessRuleError: 400,
    AuthenticationError: 401,
    AuthorizationError: 403,
}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def on_app_error(_: Request, exc: AppError):
        status = _STATUS.get(type(exc), 400)
        headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
        return JSONResponse(
            status_code=status,
            content={"error": {"code": exc.code, "message": exc.message}},
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    def on_validation(_: Request, exc: RequestValidationError):
        details = [f"{'.'.join(str(x) for x in e['loc'])}: {e['msg']}" for e in exc.errors()]
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "VALIDATION_ERROR", "message": "; ".join(details)}},
        )

    @app.exception_handler(StarletteHTTPException)
    def on_http(_: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": f"HTTP_{exc.status_code}", "message": str(exc.detail)}},
        )