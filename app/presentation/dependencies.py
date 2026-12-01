"""Sesión de BD por solicitud y armado (inyección) de servicios con sus repositorios."""
from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.services.categoria_service import CategoriaService
from app.application.services.herramienta_service import HerramientaService
from app.application.services.prestamo_service import PrestamoService
from app.application.services.solicitante_service import SolicitanteService
from app.infrastructure.database import SessionLocal
from app.infrastructure.repositories.repositories import (
    CategoriaRepository, HerramientaRepository, PrestamoRepository, SolicitanteRepository,
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_categoria_service(db: Session = Depends(get_db)) -> CategoriaService:
    return CategoriaService(CategoriaRepository(db), HerramientaRepository(db))


def get_herramienta_service(db: Session = Depends(get_db)) -> HerramientaService:
    return HerramientaService(HerramientaRepository(db), CategoriaRepository(db), PrestamoRepository(db))


def get_solicitante_service(db: Session = Depends(get_db)) -> SolicitanteService:
    return SolicitanteService(SolicitanteRepository(db), PrestamoRepository(db))


def get_prestamo_service(db: Session = Depends(get_db)) -> PrestamoService:
    return PrestamoService(PrestamoRepository(db), HerramientaRepository(db),
                           SolicitanteRepository(db), CategoriaRepository(db))
