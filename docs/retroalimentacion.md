# Registro de Retroalimentación y Mejoras Implementadas

Documento de trazabilidad entre las observaciones recibidas en las evaluaciones anteriores (Entregas I y II) y los cambios verificados en la versión final (`v1.0`) del proyecto **API de Préstamo de Herramientas (ICINF1108)**.

## 1. Matriz de Observaciones de Entregas I y II (Punto 5.2)

| ID / Observación recibida | Cambio y evidencia (acción, archivo, commit/PR) | Comprobación / estado |
| :--- | :--- | :--- |
| **R-01** · *[Ej.: Uniformar formato de respuestas de error HTTP y validaciones de negocio en préstamos/herramientas]* | Se estandarizó el esquema global de errores (`error.code`, `error.message`, `error.details`) y se reforzaron las reglas de dominio de disponibilidad y unicidad de código (`HER-001`). Archivos: `app/presentation/error_handlers.py`, `app/domain/`. Commit/PR: `[#PR / hash]`. | Verificado mediante pruebas unitarias, de integración y E2E (`pytest`); respuestas `400/404/409/422` consistentes. **Estado: Resuelta.** |
| **R-02** · *[Ej.: Asegurar migraciones versionadas limpias, datos iniciales reproducibles y paginación/ordenamiento en listados]* | Se consolidó el historial de migraciones con Alembic, el seeder idempotente y los filtros/orden/paginación en los endpoints de consulta. Archivos: `migrations/`, `app/infrastructure/seeders/`, `app/presentation/routers/`. Commit/PR: `[#PR / hash]`. | Validado levantando base limpia con `alembic upgrade head` y pruebas de integración contra PostgreSQL. **Estado: Resuelta.** |
| **R-03** · *[Agrega aquí cualquier otra observación puntual recibida en Entrega I o II]* | *[Acción aplicada y archivos modificados]*. Commit/PR: `[#PR / hash]`. | *[Prueba o revisión ejecutada y resultado]*. **Estado: Resuelta.** |

## 2. Ampliaciones Incorporadas en Entrega III (Seguridad, Pruebas y Operación)

| Área | Incorporación realizada | Evidencia en el repositorio | Comprobación / estado |
| :--- | :--- | :--- | :--- |
| **Autenticación y permisos (5.5)** | Registro y login con hash seguro, `access_token` JWT de corta duración, `refresh_token` opaco con rotación y revocación en cookie `HttpOnly`, control de intentos fallidos y autorización por rol (`admin_panol` vs `solicitante`) con respuestas `401` y `403`. | `app/presentation/routers/auth.py`, `app/presentation/dependencies.py`, `app/infrastructure/security/jwt_provider.py` | Validado en `tests/unit/`, `tests/integration/` y `tests/e2e/` + Swagger UI. **Estado: Resuelta.** |
| **Recuperación de contraseña (5.6)** | Emisión de JWT exclusivo (`type="recovery"`) con `jti` de uso único, caducidad breve e invalidación de sesiones previas al restablecer contraseña. | `app/application/services/auth_service.py`, `app/infrastructure/security/jwt_provider.py` | Verificado rechazo de segundo uso, token vencido/alterado y clave anterior en `tests/e2e/`. **Estado: Resuelta.** |
| **Pruebas automatizadas (5.7)** | Suite `pytest` en tres niveles (`unit`, `integration`, `e2e`) sobre base de datos de prueba aislada con migraciones, 22 casos aprobados y cobertura superior al 85%. | `tests/conftest.py`, `tests/unit/`, `tests/integration/`, `tests/e2e/`, `pytest.ini` | Ejecución reproducible por nivel y reporte de cobertura ≥ 85%. **Estado: Resuelta.** |
| **Contenedores, CI/CD y Kubero (5.3, 5.8, 5.9)** | `Dockerfile` no-root con migraciones al arranque, `compose.yaml` con PostgreSQL persistente y visualizador de BD, pipeline de calidad/pruebas en GitHub Actions y despliegue operativo en Kubero UCT (`https://backendv2.inf.uct.cl`). | `Dockerfile`, `.dockerignore`, `compose.yaml`, `.github/workflows/ci-cd.yml` | Build/push en `ghcr.io` y endpoints verificados en `https://backendv2.inf.uct.cl/docs`. **Estado: Resuelta.** |