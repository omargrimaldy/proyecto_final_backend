# backend-2026-grupo-XX · API de Préstamo de Herramientas

ICINF1108 · Desarrollo de Backend · Universidad Católica de Temuco

API REST (FastAPI + SQLAlchemy + PostgreSQL + Alembic) para administrar el pañol de herramientas de un taller o laboratorio:
categorías, herramientas, solicitantes y préstamos con devolución.
Problemática (P1–P7), diagramas, reglas y guion de defensa: [`docs/PROYECTO.md`](docs/PROYECTO.md).

## Integrantes y responsabilidades

| Integrante | Responsabilidad principal |
|---|---|
| (nombre) — jefe de grupo | Coordinación y seguimiento + Documentación e integración |
| (nombre) | Dominio y datos |
| (nombre) | API y lógica de negocio |
| (nombre) | Calidad y pruebas |

## Instalación y ejecución (desde una copia limpia)

Requisitos: Python 3.11+, Docker (para PostgreSQL).

```bash
git clone <url-del-repo> && cd backend-2026-grupo-XX
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
docker compose up -d               # levanta PostgreSQL

alembic upgrade head               # migraciones: crea las tablas desde cero
python -m app.infrastructure.seeders.seed   # carga inicial
uvicorn app.main:app --reload      # API en http://localhost:8000
```

Documentación OpenAPI interactiva: <http://localhost:8000/docs> · JSON: <http://localhost:8000/openapi.json>

### Variables de entorno (`.env.example`)

| Variable | Ejemplo |
|---|---|
| `DATABASE_URL` | `postgresql+psycopg2://prestamos:prestamos@localhost:5432/prestamos` |

No se suben credenciales reales: `.env` está en `.gitignore`.

### Base de datos, migraciones y seeders

- **BD:** PostgreSQL 16 en Docker (`docker-compose.yml`). El volumen conserva los datos entre reinicios.
- **Migraciones (Alembic):** `migrations/versions/0001_esquema_inicial.py` crea las 4 tablas. Comando: `alembic upgrade head`. Revertir: `alembic downgrade base`.
- **Seeders:** `python -m app.infrastructure.seeders.seed` (3 categorías, 6 herramientas, 3 solicitantes, 3 préstamos). Si la BD ya tiene datos no duplica; `--reset` borra y recarga.

## Arquitectura por capas

```
app/main.py                      # ensambla la API (routers + manejo de errores)
app/presentation/                # CAPA DE PRESENTACIÓN: recibe HTTP
    routers/                     #   endpoints (sin lógica ni consultas SQL)
    schemas/dtos/                #   DTO de entrada/salida y validaciones de formato
    dependencies.py              #   sesión de BD por solicitud + armado de servicios
    error_handlers.py            #   errores -> JSON uniforme {"error": {...}}
app/application/services/        # CAPA DE APLICACIÓN: casos de uso, coordina dominio y repositorios
app/domain/                      # CAPA DE DOMINIO: entidades, enums, reglas y excepciones (Python puro)
app/infrastructure/              # CAPA DE INFRAESTRUCTURA
    database.py                  #   engine y sesiones
    models/                      #   modelos ORM (SQLAlchemy)
    mappers/                     #   conversión modelo ORM <-> entidad de dominio
    repositories/                #   acceso y persistencia (único lugar con consultas)
    seeders/                     #   carga inicial
migrations/                      # Alembic (env.py, versions/)
tests_manual/                    # casos de prueba (.http + script con esperado/obtenido)
```

### Recorrido de una solicitud (`POST /prestamos`)

```
Cliente
  -> routers/prestamos.py        valida el DTO PrestamoIn (422 si el formato es inválido)
  -> dependencies.py             abre la sesión de BD e instancia PrestamoService con sus repositorios
  -> PrestamoService.crear       verifica que existan herramienta y solicitante (404), aplica domain/rules.py
                                 (fechas, plazo máximo, límite de préstamos: 400) y que la herramienta esté
                                 disponible (409)
  -> PrestamoRepository          traduce entidad -> modelo ORM con el mapper, hace INSERT y commit
  -> HerramientaRepository       actualiza la herramienta a estado "prestada"
  -> PostgreSQL
  <- entidad Prestamo (dominio) -> PrestamoOut (DTO) -> 201 Created
```

Si una regla falla, el servicio lanza una excepción de dominio y `error_handlers.py` la convierte en el JSON de error con el código HTTP correspondiente.

## Contrato REST (OpenAPI)

Todas las URIs usan sustantivos plurales. Total: **21 endpoints**.

| Recurso | Método y ruta | Descripción | Códigos |
|---|---|---|---|
| Categorías | `POST /categorias` | Crear | 201, 409, 422 |
| | `GET /categorias` | Listar (filtro activa, orden, paginación) | 200, 422 |
| | `GET /categorias/{id}` | Obtener | 200, 404 |
| | `PUT /categorias/{id}` | Actualizar | 200, 404, 409, 422 |
| | `DELETE /categorias/{id}` | Eliminar (si no tiene herramientas) | 204, 404, 409 |
| Herramientas | `POST /herramientas` | Crear | 201, 400, 404, 409, 422 |
| | `GET /herramientas` | Listar (filtro categoria_id/estado/marca, orden, paginación) | 200, 422 |
| | `GET /herramientas/{id}` | Obtener | 200, 404 |
| | `PUT /herramientas/{id}` | Actualizar | 200, 400, 404, 409, 422 |
| | `DELETE /herramientas/{id}` | Eliminar (si no tiene historial) | 204, 404, 409 |
| Solicitantes | `POST /solicitantes` | Crear | 201, 409, 422 |
| | `GET /solicitantes` | Listar (filtro rol/activo, orden, paginación) | 200, 422 |
| | `GET /solicitantes/{id}` | Obtener | 200, 404 |
| | `PUT /solicitantes/{id}` | Actualizar | 200, 404, 409, 422 |
| | `DELETE /solicitantes/{id}` | Eliminar (si no tiene historial) | 204, 404, 409 |
| Préstamos | `POST /prestamos` | Registrar préstamo | 201, 400, 404, 409, 422 |
| | `GET /prestamos` | Listar (filtro herramienta/solicitante/estado/fechas, orden, paginación) | 200, 422 |
| | `GET /prestamos/{id}` | Obtener | 200, 404 |
| | `PUT /prestamos/{id}` | Extender plazo / editar observaciones (préstamo activo) | 200, 400, 404, 422 |
| | `PATCH /prestamos/{id}/devolver` | Registrar devolución | 200, 400, 404 |
| | `DELETE /prestamos/{id}` | Eliminar (solo si ya fue devuelto) | 204, 404, 409 |

Ejemplo de filtrado + orden + paginación (orden aplicado: filtrar → ordenar → paginar):

```
GET /herramientas?estado=disponible&ordenar_por=codigo&direccion=desc&pagina=1&limite=10
```
```json
{ "items": [], "total": 3, "pagina": 1, "limite": 10, "total_paginas": 1 }
```

Errores (siempre la misma estructura):
```json
{ "error": { "code": "RESOURCE_NOT_FOUND", "message": "No existe una herramienta con el ID solicitado", "details": [] } }
```

## Pruebas

Con la API en marcha y las migraciones + seeders aplicados:

```bash
python tests_manual/run_casos.py             # 17 verificaciones (CP1-CP5, CP7) con esperado vs obtenido
python tests_manual/run_casos.py --guardar   # crea un registro
# reiniciar la API (Ctrl+C y volver a iniciar uvicorn)
python tests_manual/run_casos.py --verificar # CP6: el registro sigue existiendo
```

- El resultado se guarda en `tests_manual/evidencias_resultado.md` (tabla esperado/obtenido).
- También hay `tests_manual/casos_prueba.http` (extensión REST Client / Thunder Client).
- **Aislamiento:** cada caso crea sus propios datos con nombres únicos y los elimina; las herramientas del seeder quedan en su estado original. Los datos del seeder se buscan por código/correo, no por ID. Para volver al estado inicial: `python -m app.infrastructure.seeders.seed --reset`.

| Caso | Qué comprueba | Esperado |
|---|---|---|
| CP1 | CRUD completo de categorías | 201, 200, 200, 204, 404 |
| CP2 | Validación inválida (código con formato incorrecto) | 422 |
| CP3 | Recurso inexistente | 404 |
| CP4 | Reglas de negocio (fechas, plazo, herramienta no disponible, flujo préstamo-devolución, doble devolución, límite de 3 préstamos) | 201 / 200 / 400 / 409 |
| CP5 | Filtro + orden + paginación | 200 con metadatos correctos |
| CP6 | Persistencia tras reiniciar | 200 |
| CP7 | Integridad referencial | 409 |
