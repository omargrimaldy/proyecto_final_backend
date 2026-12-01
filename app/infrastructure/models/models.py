"""Modelos ORM. Relaciones 1:N: Categoria->Herramienta, Herramienta->Prestamo, Solicitante->Prestamo."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class CategoriaModel(Base):
    __tablename__ = "categorias"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True)
    descripcion: Mapped[str] = mapped_column(String(200))
    dias_maximos_prestamo: Mapped[int] = mapped_column(Integer)
    activa: Mapped[bool] = mapped_column(Boolean, default=True)
    herramientas: Mapped[list["HerramientaModel"]] = relationship(back_populates="categoria")


class HerramientaModel(Base):
    __tablename__ = "herramientas"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    marca: Mapped[str] = mapped_column(String(60))
    estado: Mapped[str] = mapped_column(String(20), default="disponible")
    categoria: Mapped["CategoriaModel"] = relationship(back_populates="herramientas")
    prestamos: Mapped[list["PrestamoModel"]] = relationship(back_populates="herramienta")


class SolicitanteModel(Base):
    __tablename__ = "solicitantes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    correo: Mapped[str] = mapped_column(String(150), unique=True)
    rol: Mapped[str] = mapped_column(String(20))
    unidad: Mapped[str] = mapped_column(String(80))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    prestamos: Mapped[list["PrestamoModel"]] = relationship(back_populates="solicitante")


class PrestamoModel(Base):
    __tablename__ = "prestamos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    herramienta_id: Mapped[int] = mapped_column(ForeignKey("herramientas.id"))
    solicitante_id: Mapped[int] = mapped_column(ForeignKey("solicitantes.id"))
    fecha_prestamo: Mapped[datetime] = mapped_column(DateTime)
    fecha_devolucion_estimada: Mapped[datetime] = mapped_column(DateTime)
    fecha_devolucion_real: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    observaciones: Mapped[str] = mapped_column(String(200), default="")
    estado: Mapped[str] = mapped_column(String(20), default="activo")
    herramienta: Mapped["HerramientaModel"] = relationship(back_populates="prestamos")
    solicitante: Mapped["SolicitanteModel"] = relationship(back_populates="prestamos")
