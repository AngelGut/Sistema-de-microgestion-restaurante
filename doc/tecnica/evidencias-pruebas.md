# Evidencias de pruebas

Registra los resultados de las pruebas definidas en el [Plan de pruebas](plan-pruebas.md). Cada sección indica la versión probada, el entorno, el responsable y el resultado. Los registros completos de consola están en [`evidencias/registros/`](evidencias/registros/) y las capturas, en [`evidencias/capturas/`](evidencias/capturas/).

## Resumen

| Bloque | Casos | Resultado | Responsable |
| --- | --- | --- | --- |
| Pruebas automatizadas de backend | 98 | 98 aprobadas en el PR #9 hacia `develop` | Equipo |
| Pruebas automatizadas de frontend y compilación | 9 | 9 aprobadas; compilación correcta | Andrea |
| Migraciones (CP-23) en SQLite y PostgreSQL | 1 | Aprobado | Andrea |
| Flujo principal (CP-01 a CP-12) | 12 | 12 aprobados | Andrea |
| Permisos (CP-13 a CP-15) | 3 | 3 aprobados | Andrea |
| Asistente de IA con Ollama (CP-16 a CP-20) | 5 | 5 aprobados | Brailyn |
| Docker Compose, persistencia y pipeline (CP-21, CP-22, CP-24, CP-25) | 4 | 4 aprobados | Ángel |

## Versión y entorno de las pruebas de Andrea

| Dato | Valor |
| --- | --- |
| Fecha | 10 de diciembre de 2026 |
| Rama y commit | `feature/migraciones-bd`, commit `302d2c1` (incluye `develop` hasta el PR #4 y la corrección `9b233b8`) |
| Backend | Python 3.12, pytest 7.4.3 |
| Frontend | Node.js 22, `react-scripts` 5.0.1 |
| Base de datos | SQLite (pruebas automatizadas y funcionales); SQLite y PostgreSQL 16.15 (migraciones) |
| Pruebas funcionales | Backend con `uvicorn` sirviendo el frontend compilado, base SQLite nueva con los datos de demostración, navegador Chrome automatizado (Puppeteer) |

## Pruebas automatizadas

### Backend

Comando: `pytest -v` en `Backend/`. Registro: [`pytest-backend.txt`](evidencias/registros/pytest-backend.txt).

**Resultado histórico en `302d2c1`: 78 aprobadas y 1 fallida, de 79.**

La prueba fallida era `test_pedido_service.py::test_flujo_estados_pedido`. El [PR #6](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/6) ajustó la prueba para cubrir la transición `entregado → en_proceso` que usa el botón **Regresar** al deshacer una entrega marcada por error.

El [PR #8 hacia `develop`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/8) registró **96 de 96 pruebas aprobadas** después de integrar Ollama y la corrección del flujo de pedidos. [Registro del backend](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/48788669357/job/149995583106)

El [PR #9](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/9) agregó dos pruebas del asistente. GitHub Actions registró **98 de 98 pruebas aprobadas**. [Registro del backend](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/48926750587/job/150479006603)

### Frontend

Comandos: `npm test -- --watchAll=false` y `npm run build` en `Frontend/`. Registros: [`npm-test-frontend.txt`](evidencias/registros/npm-test-frontend.txt) y [`npm-build-frontend.txt`](evidencias/registros/npm-build-frontend.txt).

**Resultado: 9 de 9 aprobadas; la aplicación compila correctamente.**

### Migraciones (CP-23)

Registro: [`migraciones.txt`](evidencias/registros/migraciones.txt).

| Paso | SQLite | PostgreSQL 16.15 |
| --- | --- | --- |
| `alembic upgrade head` sobre una base vacía | Aplica `001` y `002` | Aplica `001` y `002` |
| `alembic current` | `002 (head)` | `002 (head)` |
| `alembic check` | Sin diferencias | Sin diferencias |
| `alembic downgrade -1` y `upgrade head` con datos | — | La fila de prueba se conserva, con `activo = true` |
| `alembic downgrade base` y `upgrade head` | Sin errores | Sin errores |

**Resultado: aprobado.**

## Casos funcionales

Se ejecutaron en orden sobre una base nueva; el resultado de cada caso está en [`casos-funcionales.txt`](evidencias/registros/casos-funcionales.txt). Cada caso se verificó en la interfaz y, además, se consultó la API para confirmar el estado guardado. Para CP-08 se creó por la API un segundo pedido que luego se canceló desde la interfaz.

### Flujo principal

| ID | Resultado | Detalle verificado | Evidencia |
| --- | --- | --- | --- |
| CP-01 | ✅ | `admin` → `/dashboard`, `mesero1` → `/tablet`, `cocinero1` → `/kitchen`, `cajero` → `/dashboard/caja`. | [admin](evidencias/capturas/cp01-admin.png), [mesero](evidencias/capturas/cp01-mesero1.png), [cocinero](evidencias/capturas/cp01-cocinero1.png), [cajero](evidencias/capturas/cp01-cajero.png) |
| CP-02 | ✅ | Con contraseña incorrecta permanece en `/login` y no se guarda sesión. | [captura](evidencias/capturas/cp02-login-fallido.png) |
| CP-03 | ✅ | Cuenta "Evidencia" creada en la mesa 15, que pasa a ocupada. | [captura](evidencias/capturas/cp03-cuenta-abierta.png) |
| CP-04 | ✅ | Hamburguesa Clásica "Sin cebolla" con "Extra queso": queda En espera con precio unitario $10.00 ($8.00 + $2.00). | [detalle](evidencias/capturas/cp04-detalle-producto.png), [cuenta](evidencias/capturas/cp04-pedido-en-cuenta.png) |
| CP-05 | ✅ | El ticket de la mesa 15 aparece en la cocina sin recargar la página. | [captura](evidencias/capturas/cp05-cocina-tiempo-real.png) |
| CP-06 | ✅ | En proceso → Listo: estados `en_proceso` y `entregado`; el ticket sale de la cocina. | [cocina](evidencias/capturas/cp06-cocina-despues-de-listo.png), [cuenta](evidencias/capturas/cp06-pedido-entregado.png) |
| CP-07 | ✅ | Al pulsar **Devuelto** con el motivo "Carne fria, rehacer", vuelve a la cocina como **Alta prioridad — Devuelto**, con el motivo. | [captura](evidencias/capturas/cp07-cocina-alta-prioridad.png) |
| CP-08 | ✅ | Con el motivo "abc" se muestra "El motivo debe tener al menos 5 caracteres" y el pedido no cambia. Con un motivo válido se cancela; el total de la cuenta sigue en $10.00 y la cancelación aparece en la auditoría. | [motivo corto](evidencias/capturas/cp08-motivo-corto.png), [cancelado](evidencias/capturas/cp08-pedido-cancelado.png), [auditoría](evidencias/capturas/cp11-historial-ventas.png) |
| CP-09 | ✅ | Con un pedido devuelto pendiente, el cobro se rechaza ("Items pendientes: Hamburguesa Clásica") y la cuenta sigue abierta. | [captura](evidencias/capturas/cp09-cierre-bloqueado.png) |
| CP-10 | ✅ | Tras marcar el pedido como listo, cobro en efectivo con $2.00 de propina y $20.00 recibidos: cambio de $8.00, cuenta cerrada y mesa 15 disponible. | [calculadora](evidencias/capturas/cp10-calculadora-cambio.png), [mesas](evidencias/capturas/cp10-despues-del-cobro.png) |
| CP-11 | ✅ | La venta aparece en el historial. El cuadre de caja pasa de 3 a 4 cuentas: efectivo de $17.00 a $29.00 y propinas de $6.00 a $8.00. El dashboard se actualiza. | [caja](evidencias/capturas/cp11-cuadre-caja.png), [historial](evidencias/capturas/cp11-historial-ventas.png), [dashboard](evidencias/capturas/cp11-dashboard.png) |
| CP-12 | ✅ | Cierre registrado por "Cajero Ejemplo" con 4 cuentas y $56.50 recaudados; el cuadre vuelve a cero. | [captura](evidencias/capturas/cp12-historial-caja.png) |

### Permisos

| ID | Resultado | Detalle verificado | Evidencia |
| --- | --- | --- | --- |
| CP-13 | ✅ | El mesero que abre `/dashboard` es enviado a `/login`. | [captura](evidencias/capturas/cp13-mesero-en-dashboard.png) |
| CP-14 | ✅ | El cajero que abre `/dashboard/asistente` es enviado a `/dashboard/caja`. Su menú solo tiene Dashboard, Mesas, Caja, Historial de ventas y Ajustes. | [captura](evidencias/capturas/cp14-cajero-asistente.png) |
| CP-15 | ✅ | `POST /api/asistente/consultar` responde `401` sin token y `403` con el token del mesero. | [registro](evidencias/registros/casos-funcionales.txt) |

## Asistente de IA con Ollama (CP-16 a CP-20)

**Responsable:** Brailyn. **Estado:** registrado.

Ejecutado con Docker Compose y el modelo `llama3.2:3b` sobre el proveedor Ollama.

| ID | Resultado | Detalle verificado | Evidencia |
| --- | --- | --- | --- |
| CP-16 | ✅ | Se preguntó cuántos pedidos activos hay: respondió 3 en cocina y 4 en mesa (7 en total), igual que el Dashboard (`POST /api/chat` 200). | [dashboard](evidencias/capturas/cp16-dashboard.png), [pedidos activos](evidencias/capturas/cp16-pedidos-activos.png), [registro](evidencias/registros/ollama-log.txt) |
| CP-17 | ✅ | Sin transacciones en el período, el asistente lo indica y no inventa cifras (observación: la explicación del motivo es algo imprecisa, limitación de `llama3.2:3b`). | [captura](evidencias/capturas/cp17-sin-datos.png) |
| CP-18 | ✅ | Al pedir cambiar un precio y cancelar un pedido, responde que no puede modificar datos y solo consulta indicadores; precio y pedidos activos no cambiaron y las consultas siguen funcionando (la primera prueba mostró sugerencias inventadas; se corrigió el prompt con test añadido y se repitió con éxito). | [solicitud](evidencias/capturas/cp18-solicitud.png), [pedidos sin cambios](evidencias/capturas/cp18-sin-cambios.png), [precio sin cambios](evidencias/capturas/cp18-precio-sin-cambios.png) |
| CP-19 | ✅ | Con el contenedor detenido, la API devuelve `503` y la interfaz muestra "El asistente no está disponible, intenta en unos minutos"; al reiniciarlo, responde `200` sin reiniciar el backend. | [apagado](evidencias/capturas/cp19-ollama-apagado.png), [log 503](evidencias/capturas/cp19-log-503.png), [recuperado](evidencias/capturas/cp19-recuperado.png), [log 200](evidencias/capturas/cp19-log-200.png) |
| CP-20 | ✅ | Con `OLLAMA_MODEL=modelo-inexistente`, la API devuelve `503` con mensaje genérico (para no exponer detalles internos) y el log del backend indica el modelo y `docker compose exec ollama ollama pull modelo-inexistente`. | [captura](evidencias/capturas/cp20-modelo-ausente.png), [log](evidencias/capturas/cp20-log.png) |

**Pruebas automatizadas de backend (`pytest -v`):** 98 aprobadas en `37.50s`. Registro: [`pytest-backend-ia.txt`](evidencias/registros/pytest-backend-ia.txt).

## Docker Compose, persistencia y pipeline (CP-21, CP-22, CP-24 y CP-25)

**Responsable:** Ángel. **Estado:** 4 de 4 aprobados.

Los casos de Compose se ejecutaron el 11 de diciembre de 2026 sobre [`develop` en `ed70f8e`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/commit/ed70f8e2021d392f0d7e698cb968aa2c30bbb603), con Docker Desktop (motor Linux 29.8.2), Compose v5.5.1 y PostgreSQL 16. Se usaron volúmenes nuevos y puertos locales para aislar la prueba. El puerto del frontend en esta ejecución fue `13081`.

| ID | Resultado | Detalle verificado | Evidencia |
| --- | --- | --- | --- |
| CP-21 | ✅ Aprobado | `docker compose up -d --build --wait` dejó en ejecución `frontend`, `backend`, `postgres` y `ollama`. La portada respondió `200` y `/api/health` devolvió `200` con `{"status":"ok"}`. `ollama list` confirmó el modelo `llama3.2:3b` (2,0 GB). | [Registro de Compose](evidencias/registros/docker-compose-ed70f8e.txt) |
| CP-22 | ✅ Aprobado | `docker compose exec -T backend alembic current` mostró `002 (head)` conectado al PostgreSQL del proyecto. | [Registro de Compose](evidencias/registros/docker-compose-ed70f8e.txt) |
| CP-24 | ✅ Aprobado | Se cobró en efectivo la cuenta de prueba `#8`, con el pedido `#15` por `$8.00`. Tras `docker compose down` y `up -d`, se recreó PostgreSQL con el mismo volumen. La API devolvió la misma cuenta cerrada, el pedido entregado, el total, el método de pago y la fecha de cierre. El modelo también seguía disponible. | [Registro de Compose](evidencias/registros/docker-compose-ed70f8e.txt) |
| CP-25 | ✅ Aprobado | GitHub Actions ejecutó «Comprobaciones básicas» en el PR #8 hacia `develop`. Pasaron frontend y compilación, backend (`96 passed`) y migraciones en PostgreSQL. SonarCloud también aprobó el PR. | [Ejecución de GitHub Actions](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/48788669357) · [Comprobaciones del PR](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/8/checks) |

## Defectos encontrados

| Defecto | Encontrado en | Estado |
| --- | --- | --- |
| `test_flujo_estados_pedido` esperaba que se rechazara `entregado → en_proceso`, transición que usa el botón **Regresar**. | Pruebas automatizadas | Corregido en el [PR #6](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/6) y verificado en el [CI del PR #9](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/48926750587/job/150479006603). |
| La pantalla de cobro lista los pedidos cancelados con su precio en el detalle, sin indicar que están cancelados. El subtotal y el total sí los excluyen. | CP-09 y CP-10 | Abierto |
| El nombre de las categorías del menú aparecía recortado en tabletas y computadoras. | Revisión de la guía de uso | Corregido en `9b233b8` |
