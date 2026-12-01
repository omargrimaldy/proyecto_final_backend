"""Ensambla la API."""
from fastapi import FastAPI

from app.presentation.error_handlers import register_error_handlers
from app.presentation.routers import categorias, herramientas, prestamos, solicitantes

app = FastAPI(
    title="API de Préstamo de Herramientas",
    version="1.0.0",
    description=("Backend para administrar el pañol de herramientas de un taller o laboratorio universitario: "
                 "categorías, herramientas, solicitantes y préstamos. ICINF1108 - Desarrollo de Backend."),
)

register_error_handlers(app)
for router in (categorias.router, herramientas.router, solicitantes.router, prestamos.router):
    app.include_router(router)


@app.get("/", tags=["Salud"], summary="Estado de la API", include_in_schema=False)
def raiz():
    return {"status": "ok", "docs": "/docs"}
