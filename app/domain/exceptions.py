"""Errores de dominio. La capa de presentación los traduce a HTTP."""


class AppError(Exception):
    code = "APP_ERROR"

    def __init__(self, message: str, code: str | None = None, details: list | None = None):
        super().__init__(message)
        self.message = message
        if code:
            self.code = code
        self.details = details or []


class NotFoundError(AppError):  # -> 404
    code = "RESOURCE_NOT_FOUND"

    def __init__(self, recurso: str):
        super().__init__(f"No existe {recurso} con el ID solicitado")


class BusinessRuleError(AppError):  # -> 400
    code = "BUSINESS_RULE_VIOLATION"


class ConflictError(AppError):  # -> 409
    code = "CONFLICT"

class AuthenticationError(AppError):
    """Error 401: Credenciales inválidas, token vencido, manipulado o revocado."""
    def __init__(self, message: str = "No autenticado o credenciales inválidas"):
        super().__init__(code="UNAUTHORIZED", message=message)


class AuthorizationError(AppError):
    """Error 403: Usuario autenticado sin permisos suficientes."""
    def __init__(self, message: str = "No tiene permisos para realizar esta operación"):
        super().__init__(code="FORBIDDEN", message=message)