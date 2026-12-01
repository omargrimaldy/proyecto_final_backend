"""Casos de uso de Categoria. Los repositorios se inyectan desde presentation/dependencies.py."""
from app.application.pagination import Pagina
from app.domain.entities import Categoria
from app.domain.exceptions import ConflictError, NotFoundError


class CategoriaService:
    def __init__(self, repo, herramientas_repo):
        self.repo = repo
        self.herramientas_repo = herramientas_repo

    def crear(self, datos: dict) -> Categoria:
        if self.repo.existe(nombre=datos["nombre"]):
            raise ConflictError("Ya existe una categoría con ese nombre", code="CATEGORIA_DUPLICADA")
        return self.repo.crear(Categoria(id=None, **datos))

    def obtener(self, id: int) -> Categoria:
        categoria = self.repo.obtener(id)
        if not categoria:
            raise NotFoundError("una categoría")
        return categoria

    def listar(self, filtros, ordenar_por, direccion, pagina, limite) -> Pagina:
        items, total = self.repo.listar(filtros, ordenar_por, direccion, pagina, limite)
        return Pagina(items, total, pagina, limite)

    def actualizar(self, id: int, datos: dict) -> Categoria:
        self.obtener(id)
        if self.repo.existe(excluir_id=id, nombre=datos["nombre"]):
            raise ConflictError("Ya existe una categoría con ese nombre", code="CATEGORIA_DUPLICADA")
        return self.repo.actualizar(Categoria(id=id, **datos))

    def eliminar(self, id: int) -> None:
        self.obtener(id)
        if self.herramientas_repo.existe(categoria_id=id):
            raise ConflictError(
                "No se puede eliminar una categoría que tiene herramientas",
                code="CATEGORIA_CON_HERRAMIENTAS",
            )
        self.repo.eliminar(id)
