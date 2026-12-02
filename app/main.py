"""Ensambla la API."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.presentation.error_handlers import register_error_handlers
from app.presentation.routers import auth, categorias, herramientas, prestamos, solicitantes

app = FastAPI(
    title="API de Préstamo de Herramientas",
    version="1.0.0",
    description=("Backend para administrar el pañol de herramientas de un taller o laboratorio universitario: "
                 "categorías, herramientas, solicitantes y préstamos. ICINF1108 - Desarrollo de Backend."),
)

origenes_permitidos = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:8000").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_permitidos,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)
for router in (auth.router, categorias.router, herramientas.router, solicitantes.router, prestamos.router):
    app.include_router(router)


@app.get("/", tags=["Salud"], summary="Estado de la API", include_in_schema=False)
def raiz():
    return {"status": "ok", "docs": "/docs"}