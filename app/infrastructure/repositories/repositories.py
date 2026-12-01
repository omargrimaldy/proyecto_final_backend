from app.domain.entities import Categoria, Herramienta, Prestamo, Solicitante
from app.infrastructure.models.models import (
    CategoriaModel, HerramientaModel, PrestamoModel, SolicitanteModel,
)
from app.infrastructure.repositories.base import BaseRepository


class CategoriaRepository(BaseRepository):
    model = CategoriaModel
    entity = Categoria


class HerramientaRepository(BaseRepository):
    model = HerramientaModel
    entity = Herramienta


class SolicitanteRepository(BaseRepository):
    model = SolicitanteModel
    entity = Solicitante


class PrestamoRepository(BaseRepository):
    model = PrestamoModel
    entity = Prestamo
