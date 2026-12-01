# Proyecto: préstamo de herramientas (pañol de taller/laboratorio)

## 1. Problemática (P1–P7)

**P1. Situación actual.** El pañol de herramientas del taller registra los préstamos en un cuaderno. Al pedir una herramienta no se sabe si está disponible o quién la tiene, y las devoluciones atrasadas se detectan solo al revisar el cuaderno a mano.

**P2. Quiénes lo experimentan.** Estudiantes y docentes (necesitan herramientas para prácticas), y el encargado del pañol (registra préstamos y devoluciones).

**P3. Consecuencias.** (1) Herramientas prestadas dos veces o que no se devuelven y nadie sabe dónde están. (2) Tiempo perdido buscando en el cuaderno quién tiene cada herramienta. (3) Herramientas en mantención o fuera de servicio que se entregan por error.

**P4. Información que administra el sistema.** Se registran, consultan, modifican y eliminan categorías de herramientas (con su plazo máximo de préstamo), herramientas (código, marca, estado), solicitantes (rol, unidad) y préstamos (fechas, estado, observaciones).

**P5. Acciones que debe permitir la API.**
1. El sistema debe permitir registrar categorías con su plazo máximo de préstamo.
2. El sistema debe permitir registrar herramientas asociadas a una categoría.
3. El sistema debe permitir filtrar herramientas por estado, categoría y marca, con orden y paginación.
4. El sistema debe permitir registrar solicitantes con rol y correo.
5. El sistema debe permitir registrar el préstamo de una herramienta disponible a un solicitante.
6. El sistema debe permitir extender el plazo de un préstamo activo.
7. El sistema debe permitir registrar la devolución de una herramienta, dejándola disponible.
8. El sistema debe permitir listar préstamos por herramienta, solicitante, estado y rango de fechas.
9. El sistema debe permitir eliminar registros que no tengan datos dependientes.

**P6. Exclusiones de esta versión.** (1) Autenticación y permisos por rol. (2) Cálculo de multas o sanciones por atraso. (3) Notificaciones o recordatorios de devolución. (4) Interfaz gráfica (frontend).

**P7. Criterios de aceptación.**
1. No se puede prestar una herramienta que no está disponible (409).
2. El plazo de un préstamo no puede superar el máximo de su categoría, y un solicitante no puede tener más de 3 préstamos activos (400).
3. Al registrar un préstamo la herramienta pasa a "prestada" y al devolverla vuelve a "disponible".
4. Los datos creados siguen disponibles después de reiniciar la API.
5. Un mismo `GET` filtra, ordena y pagina con `total` y `total_paginas` calculados sobre el filtro.
6. Todo error controlado devuelve el JSON uniforme `{"error": {...}}`.

## 2. Modelo del dominio

### Diagrama de datos (relaciones 1:N)

```mermaid
erDiagram
    CATEGORIAS ||--o{ HERRAMIENTAS : "agrupa"
    HERRAMIENTAS ||--o{ PRESTAMOS : "se presta en"
    SOLICITANTES ||--o{ PRESTAMOS : "solicita"
    CATEGORIAS { int id PK
        string nombre UK
        string descripcion
        int dias_maximos_prestamo
        bool activa }
    HERRAMIENTAS { int id PK
        int categoria_id FK
        string codigo UK
        string nombre
        string marca
        string estado }
    SOLICITANTES { int id PK
        string nombre
        string correo UK
        string rol
        string unidad
        bool activo }
    PRESTAMOS { int id PK
        int herramienta_id FK
        int solicitante_id FK
        datetime fecha_prestamo
        datetime fecha_devolucion_estimada
        datetime fecha_devolucion_real
        string observaciones
        string estado }
```

### Diagrama de clases

```mermaid
classDiagram
    class Categoria { +int id +str nombre +str descripcion +int dias_maximos_prestamo +bool activa }
    class Herramienta { +int id +int categoria_id +str codigo +str nombre +str marca +EstadoHerramienta estado }
    class Solicitante { +int id +str nombre +str correo +RolSolicitante rol +str unidad +bool activo }
    class Prestamo { +int id +int herramienta_id +int solicitante_id +datetime fecha_prestamo +datetime fecha_devolucion_estimada +datetime fecha_devolucion_real +str observaciones +EstadoPrestamo estado }
    Categoria "1" --> "*" Herramienta
    Herramienta "1" --> "*" Prestamo
    Solicitante "1" --> "*" Prestamo
```

### Validaciones (tipo/formato): los 6 tipos exigidos

| Tipo | Ejemplo en el proyecto |
|---|---|
| Longitud | `nombre` de herramienta 3–100 caracteres; `observaciones` máx. 200 |
| Numérica | `dias_maximos_prestamo` 1–30; `limite` de paginación 1–100 |
| Valores permitidos | `EstadoHerramienta`, `RolSolicitante`, `EstadoPrestamo` (Enum) |
| Formato | `codigo` con patrón `HER-001`; `correo` (EmailStr); fechas ISO 8601 |
| Existencia relacionada | Crear herramienta exige que la categoría exista; crear préstamo exige herramienta y solicitante (404) |
| Regla de negocio | Ver siguiente tabla |

### Reglas de negocio (`app/domain/rules.py` y servicios)

| Regla | Código de error | HTTP |
|---|---|---|
| La devolución estimada debe ser posterior a la fecha de préstamo | `PRESTAMO_FECHAS_INVALIDAS` | 400 |
| El plazo no puede superar los días máximos de la categoría | `PRESTAMO_DURACION_EXCEDIDA` | 400 |
| Un solicitante no puede tener más de 3 préstamos activos | `LIMITE_PRESTAMOS_EXCEDIDO` | 400 |
| No se presta una herramienta de categoría inactiva ni a un solicitante inactivo | `CATEGORIA_INACTIVA` / `SOLICITANTE_INACTIVO` | 400 |
| El estado "prestada" solo lo asigna un préstamo, no se puede fijar a mano | `ESTADO_SOLO_POR_PRESTAMO` | 400 |
| Solo se presta una herramienta en estado "disponible" | `HERRAMIENTA_NO_DISPONIBLE` | 409 |
| No se elimina un préstamo activo, ni registros con dependientes | `PRESTAMO_ACTIVO`, `CATEGORIA_CON_HERRAMIENTAS`, ... | 409 |

## 3. Guion de preparación para la defensa

Preguntas que cualquiera del grupo debe poder responder (se sortea quién presenta):

1. **¿Qué hace cada capa?** presentation recibe HTTP y valida DTO; application coordina casos de uso; domain tiene entidades y reglas sin depender de FastAPI ni de la BD; infrastructure habla con la BD (ORM, mappers, repositorios, seeders).
2. **Sigan `POST /prestamos`** de router a base de datos (ver diagrama del README). Archivos: `routers/prestamos.py` → `dependencies.py` → `prestamo_service.py` → `rules.py` → `repositories.py` → `mappers.py` → `models.py`.
3. **¿Para qué sirve el mapper?** Convierte el modelo ORM (tabla) en entidad de dominio y viceversa, para que el dominio no dependa de SQLAlchemy.
4. **¿Por qué no hay consultas SQL en los routers?** Para separar responsabilidades: el router solo traduce HTTP; el servicio decide; el repositorio consulta.
5. **¿Diferencia entre 400, 409 y 422?** 422: el dato no cumple el esquema (Pydantic). 400: el dato es válido pero viola una regla de negocio. 409: choca con el estado actual (herramienta ya prestada, código duplicado, dependencias).
6. **¿Cómo se garantiza filtrar → ordenar → paginar?** `BaseRepository.listar`: `WHERE` con los filtros, `COUNT` sobre esos mismos filtros para `total`, luego `ORDER BY`, `OFFSET` y `LIMIT`.
7. **¿Qué hace Alembic?** Versiona el esquema: `alembic upgrade head` crea las tablas desde cero de forma reproducible.
8. **¿Cómo comprueban la persistencia?** `run_casos.py --guardar`, reinicio de la API, `--verificar`.
9. **¿Qué pasa con el estado de la herramienta al prestar y devolver?** `PrestamoService.crear` la deja "prestada" y `devolver` la deja "disponible". Limitación: son dos commits separados, no una sola transacción; una mejora es usar una unidad de trabajo.
10. **Limitaciones y mejoras:** sin autenticación; sin multas por atraso; mejoras: JWT con roles, recordatorios de devolución, interfaz web, pruebas automatizadas con pytest, transacción única al prestar/devolver.

## 4. Orden sugerido de la presentación (máx. 15 diapositivas)

1. Problema, usuarios y alcance (P1–P7) · 2. Modelo, relaciones y reglas · 3. Contrato OpenAPI, capas, recorrido de una solicitud, migraciones y seeders · 4. Demostración en vivo (4 endpoints: 2 exitosos, 1 error, 1 con filtro/orden/paginación; persistencia tras reinicio) · 5. Decisiones, limitaciones y mejoras.
