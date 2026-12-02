from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.domain.enums import RolSolicitante
from app.infrastructure.models.models import UsuarioModel
from app.presentation.dependencies import get_current_user, get_solicitante_service, require_admin
from app.presentation.schemas.dtos.common import Direccion, PaginaOut, a_pagina, err
from app.presentation.schemas.dtos.solicitante import SolicitanteIn, SolicitanteOut

router = APIRouter(prefix="/solicitantes", tags=["Solicitantes"])


@router.post("", response_model=SolicitanteOut, status_code=201, summary="Crear solicitante",
             description="Registra a una persona que puede pedir herramientas. El correo debe ser válido y único.",
             responses={401: err("No autenticado"), 403: err("Sin permisos"), 409: err("Correo duplicado"), 422: err("Datos inválidos")})
def crear(
    datos: SolicitanteIn,
    servicio=Depends(get_solicitante_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.crear(datos.model_dump())


@router.get("", response_model=PaginaOut[SolicitanteOut], summary="Listar solicitantes",
            description="Filtra (rol, activo), ordena y pagina.",
            responses={401: err("No autenticado"), 422: err("Parámetros inválidos")})
def listar(
    rol: RolSolicitante | None = None,
    activo: bool | None = None,
    ordenar_por: Literal["id", "nombre", "correo"] = "nombre",
    direccion: Direccion = "asc",
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    servicio=Depends(get_solicitante_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return a_pagina(servicio.listar({"rol": rol, "activo": activo}, ordenar_por, direccion, pagina, limite))


@router.get("/{solicitante_id}", response_model=SolicitanteOut, summary="Obtener solicitante por ID",
            description="Devuelve un solicitante.",
            responses={401: err("No autenticado"), 404: err("No existe")})
def obtener(
    solicitante_id: int,
    servicio=Depends(get_solicitante_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return servicio.obtener(solicitante_id)


@router.put("/{solicitante_id}", response_model=SolicitanteOut, summary="Actualizar solicitante",
            description="Reemplaza los datos del solicitante.",
            responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("Correo duplicado"), 422: err("Datos inválidos")})
def actualizar(
    solicitante_id: int,
    datos: SolicitanteIn,
    servicio=Depends(get_solicitante_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.actualizar(solicitante_id, datos.model_dump())


@router.delete("/{solicitante_id}", status_code=204, summary="Eliminar solicitante",
               description="Elimina al solicitante si no tiene historial de préstamos.",
               responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("Tiene préstamos")})
def eliminar(
    solicitante_id: int,
    servicio=Depends(get_solicitante_service),
    _: UsuarioModel = Depends(require_admin),
):
    servicio.eliminar(solicitante_id)
    return Response(status_code=204)