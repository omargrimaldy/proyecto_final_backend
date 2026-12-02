from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.domain.enums import EstadoPrestamo
from app.infrastructure.models.models import UsuarioModel
from app.presentation.dependencies import get_current_user, get_prestamo_service, require_admin
from app.presentation.schemas.dtos.common import Direccion, PaginaOut, a_pagina, err
from app.presentation.schemas.dtos.prestamo import PrestamoIn, PrestamoOut, PrestamoUpdate

router = APIRouter(prefix="/prestamos", tags=["Préstamos"])


@router.post("", response_model=PrestamoOut, status_code=201, summary="Registrar préstamo",
             description=("Presta una herramienta a un solicitante y la marca como 'prestada'. Reglas: devolución posterior al "
                          "préstamo, plazo máximo según la categoría, herramienta disponible, máximo 3 préstamos activos "
                          "por solicitante, solicitante y categoría activos."),
             responses={400: err("Regla de negocio violada"), 401: err("No autenticado"), 404: err("Herramienta o solicitante no existe"),
                        409: err("Herramienta no disponible"), 422: err("Datos inválidos")})
def crear(
    datos: PrestamoIn,
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return servicio.crear(datos.model_dump())


@router.get("", response_model=PaginaOut[PrestamoOut], summary="Listar préstamos",
            description=("Filtra (herramienta_id, solicitante_id, estado, desde, hasta), ordena y pagina. "
                         "Ej: /prestamos?estado=activo&ordenar_por=fecha_devolucion_estimada&direccion=asc&pagina=1&limite=10"),
            responses={401: err("No autenticado"), 422: err("Parámetros inválidos")})
def listar(
    herramienta_id: int | None = Query(None, gt=0),
    solicitante_id: int | None = Query(None, gt=0),
    estado: EstadoPrestamo | None = None,
    desde: datetime | None = Query(None, description="Préstamos realizados desde esta fecha"),
    hasta: datetime | None = Query(None, description="Préstamos realizados hasta esta fecha"),
    ordenar_por: Literal["id", "fecha_prestamo", "fecha_devolucion_estimada"] = "fecha_prestamo",
    direccion: Direccion = "desc",
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(get_current_user),
):
    filtros = {"herramienta_id": herramienta_id, "solicitante_id": solicitante_id, "estado": estado,
               "fecha_prestamo_min": desde, "fecha_prestamo_max": hasta}
    return a_pagina(servicio.listar(filtros, ordenar_por, direccion, pagina, limite))


@router.get("/{prestamo_id}", response_model=PrestamoOut, summary="Obtener préstamo por ID",
            description="Devuelve un préstamo.",
            responses={401: err("No autenticado"), 404: err("No existe")})
def obtener(
    prestamo_id: int,
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(get_current_user),
):
    return servicio.obtener(prestamo_id)


@router.put("/{prestamo_id}", response_model=PrestamoOut, summary="Extender préstamo",
            description="Cambia la devolución estimada y las observaciones de un préstamo activo, revalidando el plazo máximo.",
            responses={400: err("Regla de negocio"), 401: err("No autenticado"), 403: err("Sin permisos"),
                       404: err("No existe"), 422: err("Datos inválidos")})
def extender(
    prestamo_id: int,
    datos: PrestamoUpdate,
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.extender(prestamo_id, datos.model_dump())


@router.patch("/{prestamo_id}/devolver", response_model=PrestamoOut, summary="Registrar devolución",
              description="Marca el préstamo como devuelto y deja la herramienta disponible.",
              responses={400: err("El préstamo ya fue devuelto"), 401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe")})
def devolver(
    prestamo_id: int,
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(require_admin),
):
    return servicio.devolver(prestamo_id)


@router.delete("/{prestamo_id}", status_code=204, summary="Eliminar préstamo",
               description="Elimina un préstamo ya devuelto.",
               responses={401: err("No autenticado"), 403: err("Sin permisos"), 404: err("No existe"), 409: err("El préstamo está activo")})
def eliminar(
    prestamo_id: int,
    servicio=Depends(get_prestamo_service),
    _: UsuarioModel = Depends(require_admin),
):
    servicio.eliminar(prestamo_id)
    return Response(status_code=204)