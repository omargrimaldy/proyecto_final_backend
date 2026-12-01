"""Ejecuta los casos de prueba contra la API en marcha y muestra esperado vs obtenido.

    python tests_manual/run_casos.py               # casos CP1..CP5 y CP7 (se limpian solos)
    python tests_manual/run_casos.py --guardar     # crea un registro para probar persistencia
    (reiniciar la API)
    python tests_manual/run_casos.py --verificar   # CP6: comprueba que el registro sigue existiendo

Los datos del seeder se buscan por código/correo (no por ID), así funciona aunque los IDs cambien.
Aislamiento: cada caso crea sus propios datos con nombres únicos y los elimina al terminar; el estado de las
herramientas del seeder queda igual que al inicio. Para volver al estado inicial: seed --reset.
Genera tests_manual/evidencias_resultado.md como evidencia.
"""
import sys
import time
from pathlib import Path

import httpx

BASE = "http://localhost:8000"
AQUI = Path(__file__).parent
ARCHIVO_ID = AQUI / ".persistencia_id"
c = httpx.Client(base_url=BASE, timeout=10)
filas = []
SUF = str(int(time.time()))


def registrar(caso, entrada, esperado, obtenido, ok):
    filas.append((caso, entrada, esperado, obtenido, "OK" if ok else "FALLA"))
    print(f"[{'OK' if ok else 'FALLA'}] {caso}: esperado {esperado} | obtenido {obtenido}")


def code(r):
    try:
        return r.json()["error"]["code"]
    except Exception:
        return "sin-formato-error"


def todos(ruta, **params):
    return c.get(ruta, params={**params, "limite": 100}).json()["items"]


def herramienta(cod):
    return next(h for h in todos("/herramientas") if h["codigo"] == cod)


def solicitante(correo):
    return next(s for s in todos("/solicitantes") if s["correo"] == correo)


def esperar_error(caso, entrada, r, status, codigo):
    registrar(caso, entrada, f"{status} {codigo}", f"{r.status_code} {code(r)}",
              r.status_code == status and code(r) == codigo)


def casos_principales():
    # ---------- CP1 CRUD completo (categorías) ----------
    datos = {"nombre": f"Categoría Test {SUF}", "descripcion": "Solo para pruebas", "dias_maximos_prestamo": 4, "activa": True}
    r = c.post("/categorias", json=datos)
    cid = r.json().get("id")
    registrar("CP1a Crear categoría", "POST /categorias", "201", r.status_code, r.status_code == 201)
    r = c.get(f"/categorias/{cid}")
    registrar("CP1b Obtener por ID", f"GET /categorias/{cid}", "200", r.status_code, r.status_code == 200)
    datos["dias_maximos_prestamo"] = 6
    r = c.put(f"/categorias/{cid}", json=datos)
    registrar("CP1c Actualizar", f"PUT /categorias/{cid} dias=6", "200 y dias=6",
              f"{r.status_code} dias={r.json().get('dias_maximos_prestamo')}",
              r.status_code == 200 and r.json().get("dias_maximos_prestamo") == 6)
    r = c.delete(f"/categorias/{cid}")
    registrar("CP1d Eliminar", f"DELETE /categorias/{cid}", "204", r.status_code, r.status_code == 204)
    r = c.get(f"/categorias/{cid}")
    registrar("CP1e Ya no existe", f"GET /categorias/{cid}", "404", r.status_code, r.status_code == 404)

    # ---------- CP2 validación inválida ----------
    r = c.post("/herramientas", json={"categoria_id": 1, "codigo": "XX", "nombre": "a", "marca": "Bosch", "estado": "disponible"})
    esperar_error("CP2 Validación inválida", "POST /herramientas codigo='XX', nombre='a'", r, 422, "VALIDATION_ERROR")

    # ---------- CP3 recurso inexistente ----------
    r = c.get("/herramientas/99999")
    esperar_error("CP3 Recurso inexistente", "GET /herramientas/99999", r, 404, "RESOURCE_NOT_FOUND")

    # ---------- CP4 reglas de negocio ----------
    esmeril = herramienta("HER-002")      # eléctricas: máx. 3 días, disponible en el seed
    taladro = herramienta("HER-001")      # prestada en el seed
    gabriel = solicitante("gabriel.soto@alu.uct.cl")
    maria = solicitante("maria.perez@uct.cl")
    base = {"herramienta_id": esmeril["id"], "solicitante_id": gabriel["id"], "fecha_prestamo": "2031-03-01T09:00:00"}

    r = c.post("/prestamos", json={**base, "fecha_devolucion_estimada": "2031-02-28T09:00:00"})
    esperar_error("CP4a Devolución antes del préstamo", "POST /prestamos fin<inicio", r, 400, "PRESTAMO_FECHAS_INVALIDAS")
    r = c.post("/prestamos", json={**base, "fecha_devolucion_estimada": "2031-03-11T09:00:00"})
    esperar_error("CP4b Plazo excedido", "POST /prestamos 10 días (máx. 3)", r, 400, "PRESTAMO_DURACION_EXCEDIDA")
    r = c.post("/prestamos", json={**base, "herramienta_id": taladro["id"], "fecha_devolucion_estimada": "2031-03-02T09:00:00"})
    esperar_error("CP4c Herramienta no disponible", "POST /prestamos HER-001 (prestada)", r, 409, "HERRAMIENTA_NO_DISPONIBLE")

    # CP4d flujo préstamo -> herramienta prestada -> devolución -> disponible
    r = c.post("/prestamos", json={**base, "solicitante_id": maria["id"], "fecha_devolucion_estimada": "2031-03-03T09:00:00", "observaciones": "Prueba de flujo"})
    pid = r.json().get("id")
    estado_h = c.get(f"/herramientas/{esmeril['id']}").json()["estado"]
    registrar("CP4d Registrar préstamo", "POST /prestamos HER-002", "201, préstamo activo y herramienta prestada",
              f"{r.status_code}, {r.json().get('estado')}, herramienta {estado_h}",
              r.status_code == 201 and r.json().get("estado") == "activo" and estado_h == "prestada")
    r = c.patch(f"/prestamos/{pid}/devolver")
    estado_h = c.get(f"/herramientas/{esmeril['id']}").json()["estado"]
    registrar("CP4e Devolver", f"PATCH /prestamos/{pid}/devolver", "200, devuelto y herramienta disponible",
              f"{r.status_code}, {r.json().get('estado')}, herramienta {estado_h}",
              r.status_code == 200 and r.json().get("estado") == "devuelto" and estado_h == "disponible")
    r = c.patch(f"/prestamos/{pid}/devolver")
    esperar_error("CP4f Devolver dos veces", f"PATCH /prestamos/{pid}/devolver (otra vez)", r, 400, "PRESTAMO_NO_ACTIVO")
    c.delete(f"/prestamos/{pid}")

    # CP4g límite de 3 préstamos activos (crea sus propios datos y los limpia)
    cat = c.post("/categorias", json={"nombre": f"Cat Límite {SUF}", "descripcion": "Prueba de límite", "dias_maximos_prestamo": 5, "activa": True}).json()
    sol = c.post("/solicitantes", json={"nombre": "Solicitante Límite", "correo": f"limite{SUF}@uct.cl", "rol": "estudiante", "unidad": "Ingeniería", "activo": True}).json()
    codigo_base = int(SUF) % 900000 + 100000
    herrs = [c.post("/herramientas", json={"categoria_id": cat["id"], "codigo": f"HER-{codigo_base + i}", "nombre": f"Herramienta límite {i}", "marca": "Test", "estado": "disponible"}).json() for i in range(4)]
    prestamos = []
    for h in herrs[:3]:
        rr = c.post("/prestamos", json={"herramienta_id": h["id"], "solicitante_id": sol["id"], "fecha_prestamo": "2031-04-01T09:00:00", "fecha_devolucion_estimada": "2031-04-02T09:00:00"})
        prestamos.append(rr.json().get("id"))
    r = c.post("/prestamos", json={"herramienta_id": herrs[3]["id"], "solicitante_id": sol["id"], "fecha_prestamo": "2031-04-01T09:00:00", "fecha_devolucion_estimada": "2031-04-02T09:00:00"})
    esperar_error("CP4g Límite de préstamos", "POST /prestamos cuarto préstamo activo", r, 400, "LIMITE_PRESTAMOS_EXCEDIDO")
    for pid in prestamos:
        c.patch(f"/prestamos/{pid}/devolver")
        c.delete(f"/prestamos/{pid}")
    for h in herrs:
        c.delete(f"/herramientas/{h['id']}")
    c.delete(f"/solicitantes/{sol['id']}")
    c.delete(f"/categorias/{cat['id']}")

    # ---------- CP5 filtro + orden + paginación ----------
    disponibles = sorted(todos("/herramientas", estado="disponible"), key=lambda h: h["codigo"], reverse=True)
    total = len(disponibles)
    r = c.get("/herramientas", params={"estado": "disponible", "ordenar_por": "codigo", "direccion": "desc", "pagina": 1, "limite": 1})
    j = r.json()
    r2 = c.get("/herramientas", params={"estado": "disponible", "ordenar_por": "codigo", "direccion": "desc", "pagina": 2, "limite": 1}).json()
    ok = (r.status_code == 200 and len(j["items"]) == 1 and j["total"] == total and j["total_paginas"] == total
          and j["items"][0]["codigo"] == disponibles[0]["codigo"] and r2["items"][0]["codigo"] == disponibles[1]["codigo"]
          and all(h["estado"] == "disponible" for h in j["items"]))
    registrar("CP5a Filtro+orden+paginación", "GET /herramientas?estado=disponible&ordenar_por=codigo&direccion=desc&limite=1",
              f"200, 1 item, total={total}, total_paginas={total}, mayor código primero, página 2 = segundo mayor",
              f"{r.status_code}, {len(j.get('items', []))} item, total={j.get('total')}, total_paginas={j.get('total_paginas')}", ok)
    r = c.get("/herramientas", params={"limite": 500})
    registrar("CP5b Límite inválido", "GET /herramientas?limite=500", "422", r.status_code, r.status_code == 422)

    # ---------- CP7 integridad referencial ----------
    cat1 = next(x for x in todos("/categorias") if x["nombre"] == "Herramientas manuales")
    r = c.delete(f"/categorias/{cat1['id']}")
    esperar_error("CP7 Integridad referencial", "DELETE /categorias/{id} (tiene herramientas)", r, 409, "CATEGORIA_CON_HERRAMIENTAS")


def guardar():
    nombre = "Categoría Persistencia"
    r = c.post("/categorias", json={"nombre": nombre, "descripcion": "Registro para probar persistencia", "dias_maximos_prestamo": 2, "activa": True})
    if r.status_code == 409:
        cid = next(x["id"] for x in todos("/categorias") if x["nombre"] == nombre)
    else:
        cid = r.json()["id"]
    ARCHIVO_ID.write_text(str(cid))
    print(f"Registro guardado (id={cid}). Reinicia la API y ejecuta --verificar.")


def verificar():
    cid = ARCHIVO_ID.read_text().strip()
    r = c.get(f"/categorias/{cid}")
    registrar("CP6 Persistencia tras reinicio", f"GET /categorias/{cid}", "200", r.status_code, r.status_code == 200)
    c.delete(f"/categorias/{cid}")  # limpieza


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "--guardar":
        guardar()
        sys.exit(0)
    elif modo == "--verificar":
        verificar()
    else:
        casos_principales()
    with open(AQUI / "evidencias_resultado.md", "w", encoding="utf-8") as f:
        f.write("| Caso | Entrada | Esperado | Obtenido | Resultado |\n|---|---|---|---|---|\n")
        for fila in filas:
            f.write("| " + " | ".join(str(x) for x in fila) + " |\n")
    fallas = [x for x in filas if x[4] != "OK"]
    print(f"\n{len(filas) - len(fallas)}/{len(filas)} casos OK. Evidencia en tests_manual/evidencias_resultado.md")
    sys.exit(1 if fallas else 0)
