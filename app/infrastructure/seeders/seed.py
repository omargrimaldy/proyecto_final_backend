"""Carga inicial. Uso:
    python -m app.infrastructure.seeders.seed            # carga si la BD está vacía
    python -m app.infrastructure.seeders.seed --reset    # borra todo y vuelve a cargar
"""
import sys
from datetime import datetime

from sqlalchemy import delete, func, select

from app.domain.enums import RolUsuario
from app.infrastructure.database import SessionLocal
from app.infrastructure.models.models import (
    CategoriaModel,
    HerramientaModel,
    PrestamoModel,
    RecoveryTokenModel,
    RefreshTokenModel,
    SolicitanteModel,
    UsuarioModel,
)
from app.infrastructure.security.password_hasher import hash_password


def _seed_usuarios(db) -> None:
    usuarios_iniciales = [
        {
            "email": "admin@uct.cl",
            "nombre": "Administrador Pañol",
            "password": "AdminPanol2026!",
            "rol": RolUsuario.ADMIN_PANOL.value,
        },
        {
            "email": "estudiante@uct.cl",
            "nombre": "Estudiante Solicitante",
            "password": "Estudiante2026!",
            "rol": RolUsuario.SOLICITANTE.value,
        },
    ]
    for item in usuarios_iniciales:
        existe = db.scalar(select(UsuarioModel).where(UsuarioModel.email == item["email"]))
        if not existe:
            db.add(
                UsuarioModel(
                    email=item["email"],
                    nombre=item["nombre"],
                    password_hash=hash_password(item["password"]),
                    rol=item["rol"],
                    activo=True,
                )
            )
    db.commit()


def run(reset: bool = False) -> None:
    with SessionLocal() as db:
        if reset:
            for modelo in (
                RecoveryTokenModel,
                RefreshTokenModel,
                UsuarioModel,
                PrestamoModel,
                HerramientaModel,
                SolicitanteModel,
                CategoriaModel,
            ):
                db.execute(delete(modelo))
            db.commit()

        _seed_usuarios(db)

        if db.scalar(select(func.count()).select_from(CategoriaModel)) > 0:
            print("La base ya tiene datos de negocio; usuarios verificados (usa --reset para recargar todo).")
            return

        c1 = CategoriaModel(nombre="Herramientas manuales", descripcion="Llaves, alicates, destornilladores y similares", dias_maximos_prestamo=7, activa=True)
        c2 = CategoriaModel(nombre="Herramientas eléctricas", descripcion="Taladros, esmeriles y otros equipos con motor", dias_maximos_prestamo=3, activa=True)
        c3 = CategoriaModel(nombre="Instrumentos de medición", descripcion="Multímetros, pies de metro y similares", dias_maximos_prestamo=5, activa=True)
        db.add_all([c1, c2, c3])
        db.flush()

        h1 = HerramientaModel(categoria_id=c2.id, codigo="HER-001", nombre="Taladro percutor", marca="Bosch", estado="prestada")
        h2 = HerramientaModel(categoria_id=c2.id, codigo="HER-002", nombre="Esmeril angular", marca="Makita", estado="disponible")
        h3 = HerramientaModel(categoria_id=c1.id, codigo="HER-003", nombre="Juego de llaves Allen", marca="Stanley", estado="disponible")
        h4 = HerramientaModel(categoria_id=c1.id, codigo="HER-004", nombre="Alicate universal", marca="Truper", estado="prestada")
        h5 = HerramientaModel(categoria_id=c3.id, codigo="HER-005", nombre="Multímetro digital", marca="Fluke", estado="disponible")
        h6 = HerramientaModel(categoria_id=c3.id, codigo="HER-006", nombre="Pie de metro", marca="Mitutoyo", estado="mantencion")
        db.add_all([h1, h2, h3, h4, h5, h6])

        s1 = SolicitanteModel(nombre="Gabriel Soto", correo="gabriel.soto@alu.uct.cl", rol="estudiante", unidad="Ingeniería Civil en Informática", activo=True)
        s2 = SolicitanteModel(nombre="María Pérez", correo="maria.perez@uct.cl", rol="docente", unidad="Departamento de Informática", activo=True)
        s3 = SolicitanteModel(nombre="Pedro Rojas", correo="pedro.rojas@uct.cl", rol="tecnico", unidad="Taller de Mecánica", activo=True)
        db.add_all([s1, s2, s3])
        db.flush()

        db.add_all([
            PrestamoModel(herramienta_id=h1.id, solicitante_id=s1.id, fecha_prestamo=datetime(2026, 11, 30, 9, 0), fecha_devolucion_estimada=datetime(2026, 12, 2, 18, 0), fecha_devolucion_real=None, observaciones="Para práctica de taller", estado="activo"),
            PrestamoModel(herramienta_id=h5.id, solicitante_id=s2.id, fecha_prestamo=datetime(2026, 11, 20, 10, 0), fecha_devolucion_estimada=datetime(2026, 11, 22, 18, 0), fecha_devolucion_real=datetime(2026, 11, 22, 16, 30), observaciones="Devuelto sin daños", estado="devuelto"),
            PrestamoModel(herramienta_id=h4.id, solicitante_id=s1.id, fecha_prestamo=datetime(2026, 11, 29, 11, 0), fecha_devolucion_estimada=datetime(2026, 12, 4, 18, 0), fecha_devolucion_real=None, observaciones="", estado="activo"),
        ])
        db.commit()
        print("Seeders ejecutados: 2 usuarios, 3 categorías, 6 herramientas, 3 solicitantes, 3 préstamos.")


if __name__ == "__main__":
    run(reset="--reset" in sys.argv)