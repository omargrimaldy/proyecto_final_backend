"""Esquema inicial: categorias, herramientas, solicitantes, prestamos

Revision ID: 0001
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "categorias",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.String(80), nullable=False, unique=True),
        sa.Column("descripcion", sa.String(200), nullable=False),
        sa.Column("dias_maximos_prestamo", sa.Integer, nullable=False),
        sa.Column("activa", sa.Boolean, nullable=False, server_default=sa.true()),
    )
    op.create_table(
        "solicitantes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("correo", sa.String(150), nullable=False, unique=True),
        sa.Column("rol", sa.String(20), nullable=False),
        sa.Column("unidad", sa.String(80), nullable=False),
        sa.Column("activo", sa.Boolean, nullable=False, server_default=sa.true()),
    )
    op.create_table(
        "herramientas",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("categoria_id", sa.Integer, sa.ForeignKey("categorias.id"), nullable=False),
        sa.Column("codigo", sa.String(20), nullable=False, unique=True),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("marca", sa.String(60), nullable=False),
        sa.Column("estado", sa.String(20), nullable=False, server_default="disponible"),
    )
    op.create_table(
        "prestamos",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("herramienta_id", sa.Integer, sa.ForeignKey("herramientas.id"), nullable=False),
        sa.Column("solicitante_id", sa.Integer, sa.ForeignKey("solicitantes.id"), nullable=False),
        sa.Column("fecha_prestamo", sa.DateTime, nullable=False),
        sa.Column("fecha_devolucion_estimada", sa.DateTime, nullable=False),
        sa.Column("fecha_devolucion_real", sa.DateTime, nullable=True),
        sa.Column("observaciones", sa.String(200), nullable=False, server_default=""),
        sa.Column("estado", sa.String(20), nullable=False, server_default="activo"),
    )


def downgrade() -> None:
    op.drop_table("prestamos")
    op.drop_table("herramientas")
    op.drop_table("solicitantes")
    op.drop_table("categorias")
