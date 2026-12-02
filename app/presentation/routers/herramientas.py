from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.domain.enums import EstadoHerramienta
from app.infrastructure.models.models import UsuarioModel
from app.presentation.dependencies import get_current_user, get_herramienta_service, require_admin
from app.presentation.schemas.dtos.common import Direccion, PaginaOut, a_pagina, err
from app.presentation.schemas.dtos.herramienta import HerramientaIn, HerramientaOut

router = APIRouter(prefix="/herramientas", tags=["Herramientas"])


@router.post("", response_model=HerramientaOut, status_code=201, summary="Crear herramienta",
             description=("Registra una herramienta en una categoría existente. El código (HER-001) debe ser único. "
                          "El estado 'prestada' no se puede asignar manualmente."),
             responses={400: err("Regla de negocio"), 401: err("No autenticado"), 403: err("Sin permisos"),
                        404: err("Categoría no existe"), 409: err("Código duplicado"), 422: err("Datos inválidos")})
def crear(
    datos: HerramientaIn,
    servicio=Depends(get_herramienta_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.crear(datos.model_dump())


@router.get("", response_model=PaginaOut[HerramientaOut], summary="Listar herramientas",
            description=("Filtra (categoria_id, estado, marca), ordena y pagina. Orden aplicado: filtrar, ordenar, paginar. "
                         "Ej: /herramientas?estado=disponible&ordenar_por=nombre&direccion=asc&pagina=1&limite=10"),
            responses={401: err("No autenticado"), 422: err("Parámetros inválidos")})
def listar(
    categoria_id: int | None = Query(None, gt=0),
    estado: EstadoHerramienta | None = None,
    marca: str | None = Query(None, description="Marca exacta"),
    ordenar_por: Literal["id", "codigo", "nombre", "marca"] = "nombre",
    direccion: Direccion = "asc",
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    servicio=Depends(get_herramienta_service),
    _: UsuarioModel = Depends(get_current_user),
):
    filtros = {"categoria_id": categoria_id, "estado": estado, "marca": marca}
    return a_pagina(servicio.listar(filtros, ordenar_por, direccion, pagina, limite))


@router.get("/{herramienta_id}", response_model=HerramientaOut, summary="Obtener herramienta por ID",
            description="Devuelve una herramienta.",
            responses={401: err("No autenticado"), 404: err("No existe")})
def obtener(
    herramienta_id: int,
    servicio=Depends(get_herramienta_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return servicio.obtener(herramienta_id)


@router.put("/{herramienta_id}", response_model=HerramientaOut, summary="Actualizar herramienta",
            description="Reemplaza los datos de la herramienta. Si está prestada no puede cambiar de estado.",
            responses={400: err("Regla de negocio"), 401: err("No autenticado"), 403: err("Sin permisos"),
                       404: err("No existe"), 409: err("Código duplicado o herramienta prestada"), 422: err("Datos inválidos")})
def actualizar(
    herramienta_id: int,
    datos: HerramientaIn,
    servicio=Depends(get_herramienta_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.actualizar(herramienta_id, datos.model_dump())


@router.delete("/{herramienta_id}", status_code=204, summary="Eliminar herramienta",
               description="Elimina la herramienta si no tiene historial de préstamos.",
               responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("Tiene préstamos")})
def eliminar(
    herramienta_id: int,
    servicio=Depends(get_herramienta_service),
    _: UsuarioModel = Depends(require_admin),
):
    servicio.eliminar(herramienta_id)
    return Response(status_code=204)