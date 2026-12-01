from pydantic import BaseModel, ConfigDict, Field


class CategoriaIn(BaseModel):
    nombre: str = Field(min_length=3, max_length=80)
    descripcion: str = Field(min_length=5, max_length=200)
    dias_maximos_prestamo: int = Field(ge=1, le=30, description="Plazo máximo de préstamo en días (1 a 30)")
    activa: bool = True

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "nombre": "Herramientas de soldadura", "descripcion": "Soldadoras, máscaras y accesorios",
        "dias_maximos_prestamo": 2, "activa": True}]})


class CategoriaOut(CategoriaIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
