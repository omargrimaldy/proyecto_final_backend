from enum import Enum


class EstadoHerramienta(str, Enum):
    disponible = "disponible"
    prestada = "prestada"
    mantencion = "mantencion"
    baja = "baja"


class RolSolicitante(str, Enum):
    estudiante = "estudiante"
    docente = "docente"
    tecnico = "tecnico"


class EstadoPrestamo(str, Enum):
    activo = "activo"
    devuelto = "devuelto"

class RolUsuario(str, Enum):
    ADMIN_PANOL = "admin_panol"
    SOLICITANTE = "solicitante"