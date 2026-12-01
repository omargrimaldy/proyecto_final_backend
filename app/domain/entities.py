"""Entidades del dominio: Python puro, sin FastAPI ni SQLAlchemy."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Categoria:
    id: Optional[int]
    nombre: str
    descripcion: str
    dias_maximos_prestamo: int
    activa: bool


@dataclass
class Herramienta:
    id: Optional[int]
    categoria_id: int
    codigo: str
    nombre: str
    marca: str
    estado: str


@dataclass
class Solicitante:
    id: Optional[int]
    nombre: str
    correo: str
    rol: str
    unidad: str
    activo: bool


@dataclass
class Prestamo:
    id: Optional[int]
    herramienta_id: int
    solicitante_id: int
    fecha_prestamo: datetime
    fecha_devolucion_estimada: datetime
    fecha_devolucion_real: Optional[datetime]
    observaciones: str
    estado: str
