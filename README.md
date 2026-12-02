# backend-2026-grupo-07 · API de Préstamo de Herramientas

ICINF1108 · Desarrollo de Backend · Universidad Católica de Temuco

API REST (**FastAPI + SQLAlchemy + PostgreSQL + Alembic**) para administrar el pañol de herramientas de un taller o laboratorio: autenticación JWT, control de acceso por roles, categorías, herramientas, solicitantes y préstamos con devolución.

- Problemática (P1–P7), diagramas, reglas y guion de defensa: [`docs/PROYECTO.md`](docs/PROYECTO.md)
- Trazabilidad de mejoras respecto a entregas anteriores: [`docs/retroalimentacion.md`](docs/retroalimentacion.md)

## Integrantes y responsabilidades

| Integrante | Responsabilidad principal |
|---|---|
| Omar Grimaldy | Jefe de Grupo · Arquitectura, Seguridad JWT/RBAC, Pruebas Pytest, Docker y CI/CD |

---

## Instalación y ejecución (desde una copia limpia)

Requisitos: Python 3.11+ y Docker (con Docker Compose).

### Opción A: Ejecución completa con Docker Compose (Recomendado)

```bash
git clone <url-del-repo> && cd backend-2026-grupo-07
cp .env.example .env               # Windows: copy .env.example .env
docker compose up --build -d       # levanta PostgreSQL 16 + API (aplica migraciones automáticamente)
docker compose exec api python -m app.infrastructure.seeders.seed   # carga inicial