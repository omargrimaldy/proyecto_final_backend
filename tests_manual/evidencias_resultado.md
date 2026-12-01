| Caso | Entrada | Esperado | Obtenido | Resultado |
|---|---|---|---|---|
| CP1a Crear categoría | POST /categorias | 201 | 201 | OK |
| CP1b Obtener por ID | GET /categorias/4 | 200 | 200 | OK |
| CP1c Actualizar | PUT /categorias/4 dias=6 | 200 y dias=6 | 200 dias=6 | OK |
| CP1d Eliminar | DELETE /categorias/4 | 204 | 204 | OK |
| CP1e Ya no existe | GET /categorias/4 | 404 | 404 | OK |
| CP2 Validación inválida | POST /herramientas codigo='XX', nombre='a' | 422 VALIDATION_ERROR | 422 VALIDATION_ERROR | OK |
| CP3 Recurso inexistente | GET /herramientas/99999 | 404 RESOURCE_NOT_FOUND | 404 RESOURCE_NOT_FOUND | OK |
| CP4a Devolución antes del préstamo | POST /prestamos fin<inicio | 400 PRESTAMO_FECHAS_INVALIDAS | 400 PRESTAMO_FECHAS_INVALIDAS | OK |
| CP4b Plazo excedido | POST /prestamos 10 días (máx. 3) | 400 PRESTAMO_DURACION_EXCEDIDA | 400 PRESTAMO_DURACION_EXCEDIDA | OK |
| CP4c Herramienta no disponible | POST /prestamos HER-001 (prestada) | 409 HERRAMIENTA_NO_DISPONIBLE | 409 HERRAMIENTA_NO_DISPONIBLE | OK |
| CP4d Registrar préstamo | POST /prestamos HER-002 | 201, préstamo activo y herramienta prestada | 201, activo, herramienta prestada | OK |
| CP4e Devolver | PATCH /prestamos/4/devolver | 200, devuelto y herramienta disponible | 200, devuelto, herramienta disponible | OK |
| CP4f Devolver dos veces | PATCH /prestamos/4/devolver (otra vez) | 400 PRESTAMO_NO_ACTIVO | 400 PRESTAMO_NO_ACTIVO | OK |
| CP4g Límite de préstamos | POST /prestamos cuarto préstamo activo | 400 LIMITE_PRESTAMOS_EXCEDIDO | 400 LIMITE_PRESTAMOS_EXCEDIDO | OK |
| CP5a Filtro+orden+paginación | GET /herramientas?estado=disponible&ordenar_por=codigo&direccion=desc&limite=1 | 200, 1 item, total=3, total_paginas=3, mayor código primero, página 2 = segundo mayor | 200, 1 item, total=3, total_paginas=3 | OK |
| CP5b Límite inválido | GET /herramientas?limite=500 | 422 | 422 | OK |
| CP7 Integridad referencial | DELETE /categorias/{id} (tiene herramientas) | 409 CATEGORIA_CON_HERRAMIENTAS | 409 CATEGORIA_CON_HERRAMIENTAS | OK |
