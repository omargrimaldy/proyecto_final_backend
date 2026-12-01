from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import EstadoHerramienta


class HerramientaIn(BaseModel):
    categoria_id: int = Field(gt=0)
    codigo: str = Field(pattern=r"^HER-\d{3,6}$", description="Formato HER-001")
    nombre: str = Field(min_length=3, max_length=100)
    marca: str = Field(min_length=2, max_length=60)
    estado: EstadoHerramienta = EstadoHerramienta.disponible

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "categoria_id": 1, "codigo": "HER-007", "nombre": "Martillo de goma",
        "marca": "Stanley", "estado": "disponible"}]})


class HerramientaOut(HerramientaIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
