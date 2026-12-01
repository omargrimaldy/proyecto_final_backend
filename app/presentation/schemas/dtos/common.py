from typing import Generic, Literal, TypeVar

from pydantic import BaseModel

T = TypeVar("T")
Direccion = Literal["asc", "desc"]


class ErrorDetalle(BaseModel):
    code: str
    message: str
    details: list = []


class ErrorOut(BaseModel):
    error: ErrorDetalle

    model_config = {"json_schema_extra": {"examples": [
        {"error": {"code": "RESOURCE_NOT_FOUND", "message": "No existe una herramienta con el ID solicitado", "details": []}}
    ]}}


class PaginaOut(BaseModel, Generic[T]):
    items: list[T]
    total: int
    pagina: int
    limite: int
    total_paginas: int


def a_pagina(p) -> dict:
    """Convierte la Pagina de aplicación al formato exigido (incluye total_paginas)."""
    return {"items": p.items, "total": p.total, "pagina": p.pagina,
            "limite": p.limite, "total_paginas": p.total_paginas}


def err(descripcion: str) -> dict:
    return {"model": ErrorOut, "description": descripcion}
