"""DTOs de autenticación, sesión y recuperación de contraseña (sin secretos)."""
from pydantic import BaseModel, EmailStr, Field


class RegistroRequest(BaseModel):
    email: EmailStr
    nombre: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioResponse(BaseModel):
    id: int
    email: EmailStr
    nombre: str
    rol: str
    activo: bool

    model_config = {"from_attributes": True}


class RecuperarRequest(BaseModel):
    email: EmailStr


class RestablecerRequest(BaseModel):
    token: str
    nueva_password: str = Field(min_length=12, max_length=128)