from app.application.pagination import Pagina
from app.domain.entities import Solicitante
from app.domain.exceptions import ConflictError, NotFoundError


class SolicitanteService:
    def __init__(self, repo, prestamos_repo):
        self.repo = repo
        self.prestamos_repo = prestamos_repo

    def crear(self, datos: dict) -> Solicitante:
        if self.repo.existe(correo=datos["correo"]):
            raise ConflictError("Ya existe un solicitante con ese correo", code="SOLICITANTE_DUPLICADO")
        return self.repo.crear(Solicitante(id=None, **datos))

    def obtener(self, id: int) -> Solicitante:
        solicitante = self.repo.obtener(id)
        if not solicitante:
            raise NotFoundError("un solicitante")
        return solicitante

    def listar(self, filtros, ordenar_por, direccion, pagina, limite) -> Pagina:
        items, total = self.repo.listar(filtros, ordenar_por, direccion, pagina, limite)
        return Pagina(items, total, pagina, limite)

    def actualizar(self, id: int, datos: dict) -> Solicitante:
        self.obtener(id)
        if self.repo.existe(excluir_id=id, correo=datos["correo"]):
            raise ConflictError("Ya existe un solicitante con ese correo", code="SOLICITANTE_DUPLICADO")
        return self.repo.actualizar(Solicitante(id=id, **datos))

    def eliminar(self, id: int) -> None:
        self.obtener(id)
        if self.prestamos_repo.existe(solicitante_id=id):
            raise ConflictError(
                "No se puede eliminar un solicitante con historial de préstamos",
                code="SOLICITANTE_CON_PRESTAMOS",
            )
        self.repo.eliminar(id)
