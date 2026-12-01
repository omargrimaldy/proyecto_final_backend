from app.application.pagination import Pagina
from app.domain import rules
from app.domain.entities import Herramienta
from app.domain.enums import EstadoHerramienta
from app.domain.exceptions import ConflictError, NotFoundError


class HerramientaService:
    def __init__(self, repo, categorias_repo, prestamos_repo):
        self.repo = repo
        self.categorias_repo = categorias_repo
        self.prestamos_repo = prestamos_repo

    def _validar(self, herramienta: Herramienta, excluir_id: int | None = None) -> None:
        if not self.categorias_repo.existe(id=herramienta.categoria_id):  # existencia relacionada
            raise NotFoundError("una categoría")
        if self.repo.existe(excluir_id=excluir_id, codigo=herramienta.codigo):
            raise ConflictError("Ya existe una herramienta con ese código", code="HERRAMIENTA_DUPLICADA")

    def crear(self, datos: dict) -> Herramienta:
        herramienta = Herramienta(id=None, **datos)
        self._validar(herramienta)
        rules.validar_estado_manual(herramienta.estado)
        return self.repo.crear(herramienta)

    def obtener(self, id: int) -> Herramienta:
        herramienta = self.repo.obtener(id)
        if not herramienta:
            raise NotFoundError("una herramienta")
        return herramienta

    def listar(self, filtros, ordenar_por, direccion, pagina, limite) -> Pagina:
        items, total = self.repo.listar(filtros, ordenar_por, direccion, pagina, limite)
        return Pagina(items, total, pagina, limite)

    def actualizar(self, id: int, datos: dict) -> Herramienta:
        actual = self.obtener(id)
        nueva = Herramienta(id=id, **datos)
        self._validar(nueva, excluir_id=id)
        if actual.estado == EstadoHerramienta.prestada:
            if nueva.estado != EstadoHerramienta.prestada:
                raise ConflictError(
                    "La herramienta está prestada; registra primero la devolución",
                    code="HERRAMIENTA_PRESTADA",
                )
        else:
            rules.validar_estado_manual(nueva.estado)
        return self.repo.actualizar(nueva)

    def eliminar(self, id: int) -> None:
        self.obtener(id)
        if self.prestamos_repo.existe(herramienta_id=id):
            raise ConflictError(
                "No se puede eliminar una herramienta con historial de préstamos",
                code="HERRAMIENTA_CON_PRESTAMOS",
            )
        self.repo.eliminar(id)
