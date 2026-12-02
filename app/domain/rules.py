"""Reglas de negocio (distintas de validar tipo/formato)."""
from datetime import datetime, timedelta

from app.domain.entities import Categoria
from app.domain.enums import EstadoHerramienta
from app.domain.exceptions import BusinessRuleError

MAX_PRESTAMOS_ACTIVOS = 3


def validar_fechas_prestamo(fecha_prestamo: datetime, fecha_estimada: datetime, categoria: Categoria) -> None:
    # Regla 1: la devolución no puede ser anterior (ni igual) al inicio del préstamo
    if fecha_estimada <= fecha_prestamo:
        raise BusinessRuleError(
            "La devolución estimada debe ser posterior a la fecha de préstamo",
            code="PRESTAMO_FECHAS_INVALIDAS",
        )
    # Regla 2: cada categoría define un plazo máximo de préstamo en días
    if fecha_estimada - fecha_prestamo > timedelta(days=categoria.dias_maximos_prestamo):
        raise BusinessRuleError(
            f"La categoría '{categoria.nombre}' permite préstamos de hasta "
            f"{categoria.dias_maximos_prestamo} días",
            code="PRESTAMO_DURACION_EXCEDIDA",
        )


def validar_limite_prestamos(activos: int) -> None:
    # Regla 3: un solicitante no puede tener más de 3 préstamos activos
    if activos >= MAX_PRESTAMOS_ACTIVOS:
        raise BusinessRuleError(
            f"El solicitante ya tiene {MAX_PRESTAMOS_ACTIVOS} préstamos activos",
            code="LIMITE_PRESTAMOS_EXCEDIDO",
        )


def validar_categoria_activa(categoria: Categoria) -> None:
    # Regla 4: no se prestan herramientas de categorías inactivas
    if not categoria.activa:
        raise BusinessRuleError(
            "La categoría de la herramienta está inactiva", code="CATEGORIA_INACTIVA"
        )


def validar_estado_manual(estado: str) -> None:
    # Regla 5: el estado 'prestada' solo lo asigna el sistema al registrar un préstamo
    if estado == EstadoHerramienta.prestada:
        raise BusinessRuleError(
            "El estado 'prestada' solo se asigna al registrar un préstamo",
            code="ESTADO_SOLO_POR_PRESTAMO",
        )

def validar_politica_password(password: str) -> None:
    if not password or len(password) < 12:
        raise BusinessRuleError(
            "La contraseña debe tener al menos 12 caracteres."
        )