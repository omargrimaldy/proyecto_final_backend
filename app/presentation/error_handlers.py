"""Todos los errores controlados salen con la misma estructura JSON {"error": {...}}."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.exceptions import AppError, BusinessRuleError, ConflictError, NotFoundError


def _respuesta(status: int, code: str, message: str, details: list | None = None):
    return JSONResponse(status_code=status,
                        content={"error": {"code": code, "message": message, "details": details or []}})


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error(_: Request, exc: AppError):
        if isinstance(exc, NotFoundError):
            status = 404
        elif isinstance(exc, ConflictError):
            status = 409
        elif isinstance(exc, BusinessRuleError):
            status = 400
        else:
            status = 400
        return _respuesta(status, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        detalles = [{"campo": ".".join(str(x) for x in e["loc"]), "mensaje": e["msg"]}
                    for e in exc.errors()]
        return _respuesta(422, "VALIDATION_ERROR", "Los datos enviados no son válidos", detalles)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_: Request, exc: StarletteHTTPException):
        code = "RESOURCE_NOT_FOUND" if exc.status_code == 404 else "HTTP_ERROR"
        return _respuesta(exc.status_code, code, str(exc.detail))
