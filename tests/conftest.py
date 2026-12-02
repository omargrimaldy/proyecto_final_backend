"""Configuración aislada de BD en memoria (SQLite) y cliente HTTP de pruebas."""
import os
from datetime import datetime, timedelta, timezone

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET_KEY", "test_secret_key_muy_segura_de_al_menos_32_caracteres_12345")
os.environ.setdefault("APP_ENV", "test")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.domain.enums import RolUsuario
from app.infrastructure.models.models import (
    Base,
    CategoriaModel,
    HerramientaModel,
    SolicitanteModel,
    UsuarioModel,
)
from app.infrastructure.security.password_hasher import hash_password
from app.main import app
from app.presentation.dependencies import get_db

SQLALCHEMY_TEST_URL = "sqlite://"

engine_test = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine_test)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine_test)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def datos_base(db_session):
    """Carga usuarios (admin y solicitante), categoría, herramienta y solicitante de negocio."""
    admin = UsuarioModel(
        email="admin@uct.cl",
        nombre="Admin Pañol",
        password_hash=hash_password("AdminPanol2026!"),
        rol=RolUsuario.ADMIN_PANOL.value,
        activo=True,
    )
    solicitante_user = UsuarioModel(
        email="estudiante@uct.cl",
        nombre="Estudiante UCT",
        password_hash=hash_password("Estudiante2026!"),
        rol=RolUsuario.SOLICITANTE.value,
        activo=True,
    )
    categoria = CategoriaModel(
        nombre="Herramientas Eléctricas",
        descripcion="Taladros y esmeriles",
        dias_maximos_prestamo=3,
        activa=True,
    )
    db_session.add_all([admin, solicitante_user, categoria])
    db_session.flush()

    herramienta = HerramientaModel(
        categoria_id=categoria.id,
        codigo="HER-100",
        nombre="Taladro Percutor",
        marca="Bosch",
        estado="disponible",
    )
    solicitante_negocio = SolicitanteModel(
        nombre="Estudiante UCT",
        correo="estudiante@uct.cl",
        rol="estudiante",
        unidad="Informática",
        activo=True,
    )
    db_session.add_all([herramienta, solicitante_negocio])
    db_session.commit()
    db_session.refresh(herramienta)
    db_session.refresh(solicitante_negocio)

    return {
        "admin_email": "admin@uct.cl",
        "admin_pass": "AdminPanol2026!",
        "user_email": "estudiante@uct.cl",
        "user_pass": "Estudiante2026!",
        "categoria_id": categoria.id,
        "herramienta_id": herramienta.id,
        "solicitante_id": solicitante_negocio.id,
        "ahora": datetime.now(timezone.utc),
        "devolucion_valida": datetime.now(timezone.utc) + timedelta(days=2),
    }