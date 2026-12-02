from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.infrastructure.models.models import UsuarioModel
from app.presentation.dependencies import get_categoria_service, get_current_user, require_admin
from app.presentation.schemas.dtos.categoria import CategoriaIn, CategoriaOut
from app.presentation.schemas.dtos.common import Direccion, PaginaOut, a_pagina, err

router = APIRouter(prefix="/categorias", tags=["Categorías"])


@router.post("", response_model=CategoriaOut, status_code=201, summary="Crear categoría",
             description="Registra una categoría de herramientas con su plazo máximo de préstamo. El nombre debe ser único.",
             responses={401: err("No autenticado"), 403: err("Sin permisos"), 409: err("Nombre duplicado"), 422: err("Datos inválidos")})
def crear(
    datos: CategoriaIn,
    servicio=Depends(get_categoria_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.crear(datos.model_dump())


@router.get("", response_model=PaginaOut[CategoriaOut], summary="Listar categorías",
            description="Lista con filtro (activa), orden y paginación.",
            responses={401: err("No autenticado"), 422: err("Parámetros inválidos")})
def listar(
    activa: bool | None = Query(None, description="Filtra por categorías activas/inactivas"),
    ordenar_por: Literal["id", "nombre", "dias_maximos_prestamo"] = "nombre",
    direccion: Direccion = "asc",
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    servicio=Depends(get_categoria_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return a_pagina(servicio.listar({"activa": activa}, ordenar_por, direccion, pagina, limite))


@router.get("/{categoria_id}", response_model=CategoriaOut, summary="Obtener categoría por ID",
            description="Devuelve una categoría.",
            responses={401: err("No autenticado"), 404: err("No existe")})
def obtener(
    categoria_id: int,
    servicio=Depends(get_categoria_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return servicio.obtener(categoria_id)


@router.put("/{categoria_id}", response_model=CategoriaOut, summary="Actualizar categoría",
            description="Reemplaza los datos de la categoría.",
            responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("Nombre duplicado"), 422: err("Datos inválidos")})
def actualizar(
    categoria_id: int,
    datos: CategoriaIn,
    servicio=Depends(get_categoria_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.actualizar(categoria_id, datos.model_dump())


@router.delete("/{categoria_id}", status_code=204, summary="Eliminar categoría",
               description="Elimina la categoría si no tiene herramientas.",
               responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("Tiene herramientas asociadas")})
def eliminar(
    categoria_id: int,
    servicio=Depends(get_categoria_service),
    _: UsuarioModel = Depends(require_admin),
):
    servicio.eliminar(categoria_id)
    return Response(status_code=204)