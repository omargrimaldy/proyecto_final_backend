"""Router de autenticación, renovación, cierre de sesión y recuperación."""
import os

from fastapi import APIRouter, Cookie, Depends, Response, status

from app.application.services.auth_service import AuthService
from app.domain.exceptions import AuthenticationError
from app.infrastructure.models.models import UsuarioModel
from app.presentation.dependencies import get_auth_service, get_current_user
from app.presentation.schemas.dtos.auth import (
    LoginRequest,
    RecuperarRequest,
    RegistroRequest,
    RestablecerRequest,
    TokenResponse,
    UsuarioResponse,
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"


@router.post("/registro", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar(data: RegistroRequest, service: AuthService = Depends(get_auth_service)):
    return service.registrar(data.email, data.nombre, data.password)


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    response: Response,
    service: AuthService = Depends(get_auth_service),
):
    access, refresh, _ = service.login(data.email, data.password)
    response.set_cookie(
        key="refresh_token",
        value=refresh,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/auth",
    )
    return TokenResponse(access_token=access)


@router.get("/me", response_model=UsuarioResponse)
def perfil_actual(current_user: UsuarioModel = Depends(get_current_user)):
    return current_user


@router.post("/refresh", response_model=TokenResponse)
def refrescar_sesion(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    service: AuthService = Depends(get_auth_service),
):
    if not refresh_token:
        raise AuthenticationError("No se proporcionó cookie de renovación.")
    access, nuevo_refresh = service.refrescar(refresh_token)
    response.set_cookie(
        key="refresh_token",
        value=nuevo_refresh,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/auth",
    )
    return TokenResponse(access_token=access)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def cerrar_sesion(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    service: AuthService = Depends(get_auth_service),
):
    if refresh_token:
        service.logout(refresh_token)
    response.delete_cookie(key="refresh_token", path="/auth")


@router.post("/recuperar")
def solicitar_recuperacion(
    data: RecuperarRequest,
    service: AuthService = Depends(get_auth_service),
):
    token = service.solicitar_recuperacion(data.email)
    resp = {"message": "Si el correo existe, se ha generado un enlace de recuperación."}
    if token and os.getenv("APP_ENV", "dev") != "prod":
        resp["recovery_token_dev"] = token
    return resp


@router.post("/restablecer", status_code=status.HTTP_204_NO_CONTENT)
def restablecer_password(
    data: RestablecerRequest,
    service: AuthService = Depends(get_auth_service),
):
    service.restablecer_password(data.token, data.nueva_password)