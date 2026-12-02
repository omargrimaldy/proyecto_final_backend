"""Pruebas de integración de servicios y repositorios contra BD aislada."""
from datetime import datetime, timedelta, timezone

import pytest

from app.application.services.auth_service import AuthService
from app.application.services.prestamo_service import PrestamoService
from app.domain.exceptions import AuthenticationError, BusinessRuleError, ConflictError
from app.infrastructure.models.models import HerramientaModel, UsuarioModel
from app.infrastructure.repositories.repositories import (
    CategoriaRepository,
    HerramientaRepository,
    PrestamoRepository,
    SolicitanteRepository,
)


def test_registro_y_duplicado_de_correo(db_session):
    auth = AuthService(db_session)
    creado = auth.registrar("nuevo@uct.cl", "Usuario Nuevo", "PasswordSegura123!")
    assert creado.id is not None
    assert creado.rol == "solicitante"

    with pytest.raises(ConflictError):
        auth.registrar("nuevo@uct.cl", "Usuario Duplicado", "PasswordSegura123!")


def test_bloqueo_temporal_tras_5_intentos_fallidos(db_session, datos_base):
    auth = AuthService(db_session)
    for _ in range(5):
        with pytest.raises(AuthenticationError):
            auth.login(datos_base["user_email"], "ClaveEquivocada123!")

    with pytest.raises(AuthenticationError, match="bloqueada"):
        auth.login(datos_base["user_email"], datos_base["user_pass"])


def test_rotacion_refresh_token_y_deteccion_de_reutilizacion(db_session, datos_base):
    auth = AuthService(db_session)
    _, refresh_1, _ = auth.login(datos_base["user_email"], datos_base["user_pass"])

    # Primera rotación válida
    _, refresh_2 = auth.refrescar(refresh_1)
    assert refresh_2 != refresh_1

    # Reutilizar refresh_1 debe invalidar también refresh_2 (toda la familia)
    with pytest.raises(AuthenticationError, match="Reutilización"):
        auth.refrescar(refresh_1)

    with pytest.raises(AuthenticationError):
        auth.refrescar(refresh_2)


def test_recuperacion_consume_jti_e_invalida_sesiones_previas(db_session, datos_base):
    auth = AuthService(db_session)
    _, refresh_previo, _ = auth.login(datos_base["user_email"], datos_base["user_pass"])

    recovery_token = auth.solicitar_recuperacion(datos_base["user_email"])
    assert recovery_token is not None

    auth.restablecer_password(recovery_token, "NuevaClaveSuperSegura2026!")

    # Segundo uso del mismo recovery token falla
    with pytest.raises(AuthenticationError):
        auth.restablecer_password(recovery_token, "OtraClaveMasSegura2026!")

    # El refresh token previo quedó revocado
    with pytest.raises(AuthenticationError):
        auth.refrescar(refresh_previo)


def test_crear_y_devolver_prestamo_actualiza_estado_herramienta(db_session, datos_base):
    svc = PrestamoService(
        PrestamoRepository(db_session),
        HerramientaRepository(db_session),
        SolicitanteRepository(db_session),
        CategoriaRepository(db_session),
    )
    ahora = datetime.now(timezone.utc)
    prestamo = svc.crear(
        {
            "herramienta_id": datos_base["herramienta_id"],
            "solicitante_id": datos_base["solicitante_id"],
            "fecha_prestamo": ahora,
            "fecha_devolucion_estimada": ahora + timedelta(days=2),
            "observaciones": "Prueba integración",
        }
    )
    herramienta = db_session.get(HerramientaModel, datos_base["herramienta_id"])
    assert herramienta.estado == "prestada"

    devuelto = svc.devolver(prestamo.id)
    assert devuelto.estado == "devuelto"
    db_session.refresh(herramienta)
    assert herramienta.estado == "disponible"


def test_prestamo_rechaza_exceso_plazo_categoria(db_session, datos_base):
    svc = PrestamoService(
        PrestamoRepository(db_session),
        HerramientaRepository(db_session),
        SolicitanteRepository(db_session),
        CategoriaRepository(db_session),
    )
    ahora = datetime.now(timezone.utc)
    # La categoría tiene máximo 3 días; pedir 10 días debe fallar
    with pytest.raises(BusinessRuleError):
        svc.crear(
            {
                "herramienta_id": datos_base["herramienta_id"],
                "solicitante_id": datos_base["solicitante_id"],
                "fecha_prestamo": ahora,
                "fecha_devolucion_estimada": ahora + timedelta(days=10),
                "observaciones": "",
            }
        )


def test_logout_revoca_cookie_refresh(db_session, datos_base):
    auth = AuthService(db_session)
    _, refresh, _ = auth.login(datos_base["user_email"], datos_base["user_pass"])
    auth.logout(refresh)
    with pytest.raises(AuthenticationError):
        auth.refrescar(refresh)