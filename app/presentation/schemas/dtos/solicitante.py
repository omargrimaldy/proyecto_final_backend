from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.enums import RolSolicitante


class SolicitanteIn(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    correo: EmailStr
    rol: RolSolicitante
    unidad: str = Field(min_length=2, max_length=80, description="Carrera o unidad")
    activo: bool = True

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "nombre": "Ana Muñoz", "correo": "ana.munoz@alu.uct.cl", "rol": "estudiante",
        "unidad": "Ingeniería Civil en Informática", "activo": True}]})


class SolicitanteOut(SolicitanteIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
