from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import EstadoPrestamo


class PrestamoIn(BaseModel):
    herramienta_id: int = Field(gt=0)
    solicitante_id: int = Field(gt=0)
    fecha_prestamo: datetime | None = Field(None, description="ISO 8601. Si se omite, se usa la fecha y hora actual")
    fecha_devolucion_estimada: datetime = Field(description="ISO 8601, ej. 2026-12-05T18:00:00")
    observaciones: str = Field("", max_length=200)

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "herramienta_id": 2, "solicitante_id": 1, "fecha_prestamo": "2026-12-01T09:00:00",
        "fecha_devolucion_estimada": "2026-12-03T18:00:00", "observaciones": "Para proyecto de taller"}]})


class PrestamoUpdate(BaseModel):
    """Entrada distinta para PUT: solo se puede extender el plazo y editar observaciones."""
    fecha_devolucion_estimada: datetime
    observaciones: str = Field("", max_length=200)

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "fecha_devolucion_estimada": "2026-12-04T18:00:00", "observaciones": "Extensión autorizada"}]})


class PrestamoOut(BaseModel):
    id: int
    herramienta_id: int
    solicitante_id: int
    fecha_prestamo: datetime
    fecha_devolucion_estimada: datetime
    fecha_devolucion_real: datetime | None
    observaciones: str
    estado: EstadoPrestamo
    model_config = ConfigDict(from_attributes=True)
