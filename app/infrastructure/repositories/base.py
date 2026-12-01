from enum import Enum

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.infrastructure.mappers.mappers import to_domain, to_model, to_values


class BaseRepository:
    model = None
    entity = None

    def __init__(self, db: Session):
        self.db = db

    # ---- CRUD ----
    def crear(self, entidad):
        m = to_model(self.model, entidad)
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return to_domain(self.entity, m)

    def obtener(self, id: int):
        m = self.db.get(self.model, id)
        return to_domain(self.entity, m) if m else None

    def actualizar(self, entidad):
        m = self.db.get(self.model, entidad.id)
        for campo, valor in to_values(entidad).items():
            if campo != "id":
                setattr(m, campo, valor)
        self.db.commit()
        self.db.refresh(m)
        return to_domain(self.entity, m)

    def eliminar(self, id: int) -> None:
        m = self.db.get(self.model, id)
        self.db.delete(m)
        self.db.commit()

    def contar(self, excluir_id: int | None = None, **criterios) -> int:
        stmt = select(func.count()).select_from(self.model).filter_by(**criterios)
        if excluir_id is not None:
            stmt = stmt.where(self.model.id != excluir_id)
        return self.db.scalar(stmt)

    def existe(self, excluir_id: int | None = None, **criterios) -> bool:
        return self.contar(excluir_id, **criterios) > 0

    # ---- Listado: filtrar -> ordenar -> paginar ----
    def _condiciones(self, filtros: dict) -> list:
        conds = []
        for clave, valor in filtros.items():
            if valor is None:
                continue
            if isinstance(valor, Enum):
                valor = valor.value
            if clave.endswith("_min"):
                conds.append(getattr(self.model, clave[:-4]) >= valor)
            elif clave.endswith("_max"):
                conds.append(getattr(self.model, clave[:-4]) <= valor)
            else:
                conds.append(getattr(self.model, clave) == valor)
        return conds

    def listar(self, filtros: dict, ordenar_por: str, direccion: str, pagina: int, limite: int):
        conds = self._condiciones(filtros)
        # El total se calcula SOBRE los registros que cumplen el filtro
        total = self.db.scalar(select(func.count()).select_from(self.model).where(*conds))
        col = getattr(self.model, ordenar_por)
        orden = col.asc() if direccion == "asc" else col.desc()
        stmt = (
            select(self.model)
            .where(*conds)
            .order_by(orden, self.model.id)
            .offset((pagina - 1) * limite)
            .limit(limite)
        )
        items = [to_domain(self.entity, m) for m in self.db.scalars(stmt)]
        return items, total
