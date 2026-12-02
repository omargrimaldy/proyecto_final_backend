"""Sesión de BD por solicitud y armado (inyección) de servicios con sus repositorios."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.services.auth_service import AuthService
from app.application.services.categoria_service import CategoriaService
from app.application.services.herramienta_service import HerramientaService
from app.application.services.prestamo_service import PrestamoService
from app.application.services.solicitante_service import SolicitanteService
from app.domain.enums import RolUsuario
from app.domain.exceptions import AuthenticationError, AuthorizationError
from app.infrastructure.database import SessionLocal
from app.infrastructure.models.models import UsuarioModel
from app.infrastructure.repositories.repositories import (
    CategoriaRepository,
    HerramientaRepository,
    PrestamoRepository,
    SolicitanteRepository,
)
from app.infrastructure.security.jwt_provider import decode_and_validate_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_categoria_service(db: Session = Depends(get_db)) -> CategoriaService:
    return CategoriaService(CategoriaRepository(db), HerramientaRepository(db))


def get_herramienta_service(db: Session = Depends(get_db)) -> HerramientaService:
    return HerramientaService(
        HerramientaRepository(db), CategoriaRepository(db), PrestamoRepository(db)
    )


def get_solicitante_service(db: Session = Depends(get_db)) -> SolicitanteService:
    return SolicitanteService(SolicitanteRepository(db), PrestamoRepository(db))


def get_prestamo_service(db: Session = Depends(get_db)) -> PrestamoService:
    return PrestamoService(
        PrestamoRepository(db),
        HerramientaRepository(db),
        SolicitanteRepository(db),
        CategoriaRepository(db),
    )


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UsuarioModel:
    if not creds:
        raise AuthenticationError("Falta encabezado Authorization Bearer.")

    payload = decode_and_validate_token(creds.credentials, expected_type="access")
    user = db.get(UsuarioModel, int(payload["sub"]))

    if not user or not user.activo or user.token_version != payload.get("ver"):
        raise AuthenticationError("Sesión inválida o revocada.")
    return user


def require_admin(current_user: UsuarioModel = Depends(get_current_user)) -> UsuarioModel:
    if current_user.rol != RolUsuario.ADMIN_PANOL.value:
        raise AuthorizationError("Se requiere rol de administrador de pañol.")
    return current_user