"""Modelos ORM. Relaciones 1:N: Categoria->Herramienta, Herramienta->Prestamo, Solicitante->Prestamo."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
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


class UsuarioModel(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(30), default="solicitante")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    intentos_fallidos: Mapped[int] = mapped_column(Integer, default=0)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    token_version: Mapped[int] = mapped_column(Integer, default=1)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    refresh_tokens: Mapped[list["RefreshTokenModel"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan"
    )


class RefreshTokenModel(Base):
    __tablename__ = "refresh_tokens"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    familia_id: Mapped[str] = mapped_column(String(64), index=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revocado: Mapped[bool] = mapped_column(Boolean, default=False)
    reemplazado_por: Mapped[str | None] = mapped_column(String(64), nullable=True)

    usuario: Mapped["UsuarioModel"] = relationship(back_populates="refresh_tokens")


class RecoveryTokenModel(Base):
    __tablename__ = "recovery_tokens"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"))
    jti: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usado: Mapped[bool] = mapped_column(Boolean, default=False)