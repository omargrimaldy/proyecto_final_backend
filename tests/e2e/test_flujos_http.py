"""Pruebas E2E sobre FastAPI TestClient cubriendo negocio, recuperación y roles."""
from datetime import datetime, timedelta, timezone


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_e2e_flujo_1_registro_login_prestamo_devolucion(client, datos_base):
    # 1. Registro de nuevo usuario
    r_reg = client.post(
        "/auth/registro",
        json={
            "email": "alumno.nuevo@uct.cl",
            "nombre": "Alumno Nuevo",
            "password": "ClaveAlumno2026!",
        },
    )
    assert r_reg.status_code == 201
    assert "password_hash" not in r_reg.json()

    # 2. Login y perfil /auth/me
    r_login = client.post(
        "/auth/login",
        json={"email": "alumno.nuevo@uct.cl", "password": "ClaveAlumno2026!"},
    )
    assert r_login.status_code == 200
    token_user = r_login.json()["access_token"]

    r_me = client.get("/auth/me", headers=_headers(token_user))
    assert r_me.status_code == 200
    assert r_me.json()["email"] == "alumno.nuevo@uct.cl"

    # 3. Solicitar préstamo con sesión de solicitante
    ahora = datetime.now(timezone.utc)
    r_prestamo = client.post(
        "/prestamos",
        headers=_headers(token_user),
        json={
            "herramienta_id": datos_base["herramienta_id"],
            "solicitante_id": datos_base["solicitante_id"],
            "fecha_prestamo": ahora.isoformat(),
            "fecha_devolucion_estimada": (ahora + timedelta(days=2)).isoformat(),
            "observaciones": "Préstamo E2E",
        },
    )
    assert r_prestamo.status_code == 201
    prestamo_id = r_prestamo.json()["id"]

    # 4. Devolver herramienta con sesión de administrador de pañol
    r_admin = client.post(
        "/auth/login",
        json={"email": datos_base["admin_email"], "password": datos_base["admin_pass"]},
    )
    token_admin = r_admin.json()["access_token"]

    r_dev = client.patch(
        f"/prestamos/{prestamo_id}/devolver",
        headers=_headers(token_admin),
    )
    assert r_dev.status_code == 200
    assert r_dev.json()["estado"] == "devuelto"


def test_e2e_flujo_2_recuperacion_password_uso_unico(client, datos_base):
    # 1. Solicitar token de recuperación
    r_rec = client.post("/auth/recuperar", json={"email": datos_base["user_email"]})
    assert r_rec.status_code == 200
    recovery_token = r_rec.json()["recovery_token_dev"]

    # 2. Restablecer contraseña
    nueva_clave = "NuevaPasswordE2E2026!"
    r_reset = client.post(
        "/auth/restablecer",
        json={"token": recovery_token, "nueva_password": nueva_clave},
    )
    assert r_reset.status_code == 204

    # 3. Intentar reutilizar el mismo token de recuperación debe fallar con 401
    r_reuso = client.post(
        "/auth/restablecer",
        json={"token": recovery_token, "nueva_password": "OtraPasswordDiferente2026!"},
    )
    assert r_reuso.status_code == 401

    # 4. Login con clave antigua falla (401) y con la nueva funciona (200)
    r_old = client.post(
        "/auth/login",
        json={"email": datos_base["user_email"], "password": datos_base["user_pass"]},
    )
    assert r_old.status_code == 401

    r_new = client.post(
        "/auth/login",
        json={"email": datos_base["user_email"], "password": nueva_clave},
    )
    assert r_new.status_code == 200


def test_e2e_flujo_3_control_de_acceso_y_roles_401_vs_403(client, datos_base):
    # 1. Sin token -> 401 UNAUTHORIZED
    r_sin_token = client.get("/herramientas")
    assert r_sin_token.status_code == 401
    assert r_sin_token.json()["error"]["code"] == "UNAUTHORIZED"

    # 2. Solicitante intenta crear herramienta -> 403 FORBIDDEN
    r_user = client.post(
        "/auth/login",
        json={"email": datos_base["user_email"], "password": datos_base["user_pass"]},
    )
    token_user = r_user.json()["access_token"]

    payload_herramienta = {
        "categoria_id": datos_base["categoria_id"],
        "codigo": "HER-999",
        "nombre": "Sierra Circular",
        "marca": "DeWalt",
        "estado": "disponible",
    }
    r_forbidden = client.post(
        "/herramientas",
        headers=_headers(token_user),
        json=payload_herramienta,
    )
    assert r_forbidden.status_code == 403
    assert r_forbidden.json()["error"]["code"] == "FORBIDDEN"

    # 3. Admin de pañol crea herramienta -> 201 Created
    r_admin = client.post(
        "/auth/login",
        json={"email": datos_base["admin_email"], "password": datos_base["admin_pass"]},
    )
    token_admin = r_admin.json()["access_token"]

    r_created = client.post(
        "/herramientas",
        headers=_headers(token_admin),
        json=payload_herramienta,
    )
    assert r_created.status_code == 201
    assert r_created.json()["codigo"] == "HER-999"