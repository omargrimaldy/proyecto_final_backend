"""Pruebas E2E adicionales para cubrir CRUD completo, sesiones cookie y errores HTTP."""
from datetime import datetime, timedelta, timezone


def _login_admin(client, datos_base) -> dict[str, str]:
    resp = client.post(
        "/auth/login",
        json={"email": datos_base["admin_email"], "password": datos_base["admin_pass"]},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_crud_completo_categorias_herramientas_y_solicitantes(client, datos_base):
    headers = _login_admin(client, datos_base)

    # 1. Categorías: crear, listar, obtener, actualizar, conflicto 409, eliminar
    r_cat = client.post(
        "/categorias",
        headers=headers,
        json={
            "nombre": "Soldadura",
            "descripcion": "Equipos de soldadura eléctrica y protección",
            "dias_maximos_prestamo": 4,
            "activa": True,
        },
    )
    assert r_cat.status_code == 201
    cat_id = r_cat.json()["id"]

    assert client.post(
        "/categorias",
        headers=headers,
        json={
            "nombre": "Soldadura",
            "descripcion": "Descripción duplicada con longitud válida",
            "dias_maximos_prestamo": 4,
            "activa": True,
        },
    ).status_code == 409

    assert client.get("/categorias", headers=headers).status_code == 200
    assert client.get(f"/categorias/{cat_id}", headers=headers).status_code == 200
    assert client.put(
        f"/categorias/{cat_id}",
        headers=headers,
        json={
            "nombre": "Soldadura TIG",
            "descripcion": "Equipos actualizados de soldadura",
            "dias_maximos_prestamo": 5,
            "activa": True,
        },
    ).status_code == 200
    assert client.delete(f"/categorias/{cat_id}", headers=headers).status_code == 204
    assert client.get(f"/categorias/{cat_id}", headers=headers).status_code == 404

    # 2. Herramientas: listar, obtener, actualizar, duplicado 409, eliminar
    h_id = datos_base["herramienta_id"]
    assert client.get("/herramientas", headers=headers).status_code == 200
    assert client.get(f"/herramientas/{h_id}", headers=headers).status_code == 200
    assert client.put(
        f"/herramientas/{h_id}",
        headers=headers,
        json={
            "categoria_id": datos_base["categoria_id"],
            "codigo": "HER-100",
            "nombre": "Taladro Percutor Pro",
            "marca": "Bosch",
            "estado": "disponible",
        },
    ).status_code == 200
    assert client.post(
        "/herramientas",
        headers=headers,
        json={
            "categoria_id": datos_base["categoria_id"],
            "codigo": "HER-100",
            "nombre": "Otro Taladro",
            "marca": "Makita",
            "estado": "disponible",
        },
    ).status_code == 409
    assert client.delete(f"/herramientas/{h_id}", headers=headers).status_code == 204
    assert client.get(f"/herramientas/{h_id}", headers=headers).status_code == 404

    # 3. Solicitantes: crear, listar, obtener, actualizar, duplicado 409, eliminar
    r_sol = client.post(
        "/solicitantes",
        headers=headers,
        json={
            "nombre": "Ana Torres",
            "correo": "ana.torres@uct.cl",
            "rol": "docente",
            "unidad": "Departamento de Mecánica",
            "activo": True,
        },
    )
    assert r_sol.status_code == 201
    sol_id = r_sol.json()["id"]
    assert client.post(
        "/solicitantes",
        headers=headers,
        json={
            "nombre": "Ana Duplicada",
            "correo": "ana.torres@uct.cl",
            "rol": "docente",
            "unidad": "Departamento de Mecánica",
            "activo": True,
        },
    ).status_code == 409
    assert client.get("/solicitantes", headers=headers).status_code == 200
    assert client.get(f"/solicitantes/{sol_id}", headers=headers).status_code == 200
    assert client.put(
        f"/solicitantes/{sol_id}",
        headers=headers,
        json={
            "nombre": "Ana Torres M.",
            "correo": "ana.torres@uct.cl",
            "rol": "docente",
            "unidad": "Departamento de Mecánica",
            "activo": True,
        },
    ).status_code == 200
    assert client.delete(f"/solicitantes/{sol_id}", headers=headers).status_code == 204
    assert client.get(f"/solicitantes/{sol_id}", headers=headers).status_code == 404


def test_flujo_refresh_cookie_logout_y_errores_validacion(client, datos_base):
    r_login = client.post(
        "/auth/login",
        json={"email": datos_base["admin_email"], "password": datos_base["admin_pass"]},
    )
    assert r_login.status_code == 200
    headers = {"Authorization": f"Bearer {r_login.json()['access_token']}"}

    r_ref = client.post("/auth/refresh")
    assert r_ref.status_code == 200
    assert "access_token" in r_ref.json()

    r_out = client.post("/auth/logout")
    assert r_out.status_code == 204
    assert client.post("/auth/refresh").status_code == 401

    assert client.post("/categorias", headers=headers, json={"nombre": ""}).status_code == 422
    assert client.get("/ruta-inexistente", headers=headers).status_code == 404

    ahora = datetime.now(timezone.utc)
    r_p = client.post(
        "/prestamos",
        headers=headers,
        json={
            "herramienta_id": datos_base["herramienta_id"],
            "solicitante_id": datos_base["solicitante_id"],
            "fecha_prestamo": ahora.isoformat(),
            "fecha_devolucion_estimada": (ahora + timedelta(days=1)).isoformat(),
            "observaciones": "Inicial",
        },
    )
    p_id = r_p.json()["id"]
    assert client.get("/prestamos", headers=headers).status_code == 200
    assert client.get(f"/prestamos/{p_id}", headers=headers).status_code == 200
    assert client.put(
        f"/prestamos/{p_id}",
        headers=headers,
        json={"fecha_devolucion_estimada": (ahora + timedelta(days=2)).isoformat(), "observaciones": "Extendida"},
    ).status_code == 200
    assert client.patch(f"/prestamos/{p_id}/devolver", headers=headers).status_code == 200
    assert client.delete(f"/prestamos/{p_id}", headers=headers).status_code == 204