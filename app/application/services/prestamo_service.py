from datetime import datetime

from app.application.pagination import Pagina
from app.domain import rules
from app.domain.entities import Prestamo
from app.domain.enums import EstadoHerramienta, EstadoPrestamo
from app.domain.exceptions import BusinessRuleError, ConflictError, NotFoundError


def _sin_zona(fecha: datetime | None) -> datetime | None:
    return fecha.replace(tzinfo=None) if fecha else fecha


class PrestamoService:
    def __init__(self, repo, herramientas_repo, solicitantes_repo, categorias_repo):
        self.repo = repo
        self.herramientas_repo = herramientas_repo
        self.solicitantes_repo = solicitantes_repo
        self.categorias_repo = categorias_repo

    def crear(self, datos: dict) -> Prestamo:
        inicio = _sin_zona(datos["fecha_prestamo"]) or datetime.now()
        estimada = _sin_zona(datos["fecha_devolucion_estimada"])

        herramienta = self.herramientas_repo.obtener(datos["herramienta_id"])  # existencia relacionada
        if not herramienta:
            raise NotFoundError("una herramienta")
        solicitante = self.solicitantes_repo.obtener(datos["solicitante_id"])
        if not solicitante:
            raise NotFoundError("un solicitante")
        categoria = self.categorias_repo.obtener(herramienta.categoria_id)

        if not solicitante.activo:
            raise BusinessRuleError("El solicitante está inactivo", code="SOLICITANTE_INACTIVO")
        rules.validar_categoria_activa(categoria)
        rules.validar_fechas_prestamo(inicio, estimada, categoria)
        if herramienta.estado != EstadoHerramienta.disponible:
            raise ConflictError(
                f"La herramienta no está disponible (estado: {herramienta.estado})",
                code="HERRAMIENTA_NO_DISPONIBLE",
            )
        rules.validar_limite_prestamos(
            self.repo.contar(solicitante_id=solicitante.id, estado=EstadoPrestamo.activo.value)
        )

        prestamo = self.repo.crear(Prestamo(
            id=None, herramienta_id=herramienta.id, solicitante_id=solicitante.id,
            fecha_prestamo=inicio, fecha_devolucion_estimada=estimada,
            fecha_devolucion_real=None, observaciones=datos["observaciones"],
            estado=EstadoPrestamo.activo.value,
        ))
        herramienta.estado = EstadoHerramienta.prestada.value
        self.herramientas_repo.actualizar(herramienta)
        return prestamo

    def obtener(self, id: int) -> Prestamo:
        prestamo = self.repo.obtener(id)
        if not prestamo:
            raise NotFoundError("un préstamo")
        return prestamo

    def listar(self, filtros, ordenar_por, direccion, pagina, limite) -> Pagina:
        items, total = self.repo.listar(filtros, ordenar_por, direccion, pagina, limite)
        return Pagina(items, total, pagina, limite)

    def extender(self, id: int, datos: dict) -> Prestamo:
        """PUT: cambia la devolución estimada y las observaciones de un préstamo activo."""
        prestamo = self.obtener(id)
        if prestamo.estado != EstadoPrestamo.activo:
            raise BusinessRuleError("Solo se pueden modificar préstamos activos", code="PRESTAMO_NO_ACTIVO")
        herramienta = self.herramientas_repo.obtener(prestamo.herramienta_id)
        categoria = self.categorias_repo.obtener(herramienta.categoria_id)
        nueva = _sin_zona(datos["fecha_devolucion_estimada"])
        rules.validar_fechas_prestamo(prestamo.fecha_prestamo, nueva, categoria)
        prestamo.fecha_devolucion_estimada = nueva
        prestamo.observaciones = datos["observaciones"]
        return self.repo.actualizar(prestamo)

    def devolver(self, id: int) -> Prestamo:
        prestamo = self.obtener(id)
        if prestamo.estado != EstadoPrestamo.activo:
            raise BusinessRuleError("El préstamo ya fue devuelto", code="PRESTAMO_NO_ACTIVO")
        prestamo.estado = EstadoPrestamo.devuelto.value
        prestamo.fecha_devolucion_real = datetime.now()
        prestamo = self.repo.actualizar(prestamo)
        herramienta = self.herramientas_repo.obtener(prestamo.herramienta_id)
        if herramienta.estado == EstadoHerramienta.prestada:
            herramienta.estado = EstadoHerramienta.disponible.value
            self.herramientas_repo.actualizar(herramienta)
        return prestamo

    def eliminar(self, id: int) -> None:
        prestamo = self.obtener(id)
        if prestamo.estado == EstadoPrestamo.activo:
            raise ConflictError(
                "No se puede eliminar un préstamo activo; registra primero la devolución",
                code="PRESTAMO_ACTIVO",
            )
        self.repo.eliminar(id)
