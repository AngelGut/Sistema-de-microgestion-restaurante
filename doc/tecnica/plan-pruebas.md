# Plan de pruebas

Define qué se prueba en RestoFlow, cómo y con qué criterio se considera lista la versión de entrega. Los resultados de cada ejecución se registran en [Evidencias de pruebas](evidencias-pruebas.md).

## Objetivo y alcance

Comprobar que la versión de entrega cumple los criterios de aceptación de la propuesta del proyecto:

1. Un usuario autorizado inicia sesión y registra un pedido asociado a una cuenta y una mesa.
2. La cocina visualiza el pedido y actualiza su estado; el cambio se refleja en el sistema.
3. Se cierra la cuenta y se consultan los resultados en caja y reportes.
4. El administrador consulta al asistente y recibe una respuesta basada en los indicadores, con el período y los datos usados.
5. El proyecto se levanta con Docker Compose y el pipeline de GitHub Actions se ejecuta correctamente.

Incluye la lógica de negocio, la API, los permisos por rol, el asistente de IA y sus fallos, las migraciones de base de datos, el despliegue con Docker y el pipeline. Queda fuera el módulo de inventario, que no está habilitado en esta versión.

## Niveles de prueba

| Nivel | Qué verifica | Herramienta | Ejecución |
| --- | --- | --- | --- |
| Unitarias de backend | Servicios: pedidos, cuentas, mesas, categorías, asistente, proveedores de IA y configuración. | pytest | Automática |
| Integración de API | Endpoints con base de datos de prueba: inicio de sesión, flujo de comanda, permisos y asistente. | pytest + `TestClient` de FastAPI | Automática |
| Unitarias de frontend | Funciones de formato y validación. | Jest (`react-scripts test`) | Automática |
| Migraciones | Que las migraciones se aplican, se revierten y coinciden con los modelos. | Alembic | Manual; automatización propuesta en el [RFC 0006](../RFC/0006-validacion-migraciones-ci.md) |
| Funcionales | Flujos completos por rol desde la interfaz. | Navegador | Manual |
| Despliegue | Que los servicios se levantan con Docker Compose y se comunican. | Docker Compose | Manual |
| Integración continua | Que el pipeline instala, prueba y compila en cada pull request. | GitHub Actions | Automática |

Las pruebas automatizadas del asistente usan un **proveedor de IA simulado**: no necesitan Ollama, Gemini ni conexión a internet, por lo que pueden ejecutarse en el pipeline.

## Entornos

| Entorno | Base de datos | IA | Uso |
| --- | --- | --- | --- |
| Pruebas automatizadas | SQLite en memoria, creada para cada prueba | Proveedor simulado | pytest local y en CI |
| Desarrollo local | SQLite (`Backend/restaurante.db`) | Ollama local, opcional | Pruebas manuales rápidas |
| Docker Compose | PostgreSQL 16 | Ollama en contenedor (`llama3.2:3b`) | Pruebas funcionales y de despliegue |

## Pruebas automatizadas

### Backend

| Archivo | Pruebas | Qué verifica |
| --- | --- | --- |
| `test_pedido_service.py` | 6 | Creación de pedidos, precio con adicionales, cambios de estado, edición, cancelación y devolución. |
| `test_cuenta_service.py` | 5 | Numeración de cuentas, cálculo del total sin cancelados, cierre y bloqueo del cierre con pedidos pendientes o devueltos. |
| `test_mesa_service.py` | 3 | Listado de mesas, estado según sus cuentas y mesas en mantenimiento. |
| `test_categoria_service.py` | 2 | Retiro de categorías sin borrar productos y reactivación por nombre. |
| `test_api_integration.py` | 3 | Inicio de sesión correcto y fallido, flujo completo de comanda por la API y devolución de pedidos. |
| `test_dashboard_permisos.py` | 25 | Indicadores: sin sesión responde `401`, mesero y cocinero `403`, administrador y cajero `200`. |
| `test_asistente_router.py` | 13 | Asistente: permisos, períodos y preguntas inválidos, conversión de errores del proveedor y que los errores no exponen claves. |
| `test_asistente_service.py` | 11 | Cálculo de indicadores, períodos, datos faltantes, exclusión de datos sensibles e instrucciones al modelo para consultas y solicitudes de modificación. |
| `test_ia_provider.py` | 26 | Proveedores Ollama y Gemini: respuesta correcta, timeout, conexión rechazada, registro del comando cuando falta un modelo, reintentos ante errores `5xx` y respuestas vacías. |
| `test_settings_gemini.py` | 4 | Valores por defecto de la configuración de IA y su lectura desde variables de entorno. |
| **Total** | **98** | |

Los totales incluyen las pruebas del proveedor Ollama ([RFC 0001](../RFC/0001-asistente-inteligencia-artificial.md)). Algunas pruebas se ejecutan varias veces con distintos datos (por ejemplo, una vez por rol), por lo que el total es mayor que la cantidad de funciones de prueba.

### Frontend

`src/utils/utils.test.js`: 9 pruebas de formato de precios, estados, roles y fechas, y de validación de usuario, contraseña, nombre del cliente, motivo de cancelación, cantidades y precios.

### Cómo ejecutarlas

```powershell
# Backend (desde Backend, con el entorno virtual activo)
pytest -q

# Frontend (desde Frontend)
npm test -- --watchAll=false

# Migraciones (desde Backend)
alembic upgrade head
alembic check
alembic downgrade base
alembic upgrade head
```

## Casos de prueba manuales

Se ejecutan sobre Docker Compose, con los usuarios de demostración descritos en la [guía de uso](guia-uso.md). El paso a paso de cada pantalla está en esa guía.

### Flujo principal

| ID | Caso | Pasos | Resultado esperado | Criterio |
| --- | --- | --- | --- | --- |
| CP-01 | Inicio de sesión por rol | Iniciar sesión con `admin`, `mesero1`, `cocinero1` y `cajero`. | Cada usuario llega a la pantalla de su rol. | 1 |
| CP-02 | Credenciales incorrectas | Iniciar sesión con una contraseña incorrecta. | Mensaje de error; no se abre ninguna pantalla. | 1 |
| CP-03 | Abrir cuenta | Como mesero, tocar una mesa libre y crear una cuenta. | La cuenta aparece en la mesa y en Cuentas activas; la mesa pasa a ocupada. | 1 |
| CP-04 | Registrar pedido | Agregar un producto quitando un ingrediente y con un adicional; enviar el carrito. | El pedido aparece en la cuenta como En espera, con el precio del adicional incluido. | 1 |
| CP-05 | Pedido en cocina en tiempo real | Con la pantalla de cocina abierta, enviar un pedido desde la tableta. | El ticket aparece en la cocina sin recargar, con las indicaciones del cliente. | 2 |
| CP-06 | Preparar y entregar | En cocina, pulsar En proceso y luego Listo. | El estado cambia en la cuenta del mesero; el ticket desaparece de la cocina. | 2 |
| CP-07 | Devolver un pedido | Como mesero, devolver un pedido entregado indicando el motivo. | Vuelve a la cocina como Alta prioridad, con el motivo. | 2 |
| CP-08 | Cancelar un pedido | Cancelar un pedido con un motivo de menos de 5 caracteres y luego con uno válido. | El primero se rechaza; el segundo cancela el pedido, que no suma al total y aparece en la auditoría de cancelaciones. | 3 |
| CP-09 | Cierre bloqueado | Intentar cobrar una cuenta con pedidos pendientes en cocina. | El sistema no permite cerrarla. | 3 |
| CP-10 | Cobrar | Cobrar una cuenta con todos sus pedidos entregados, en efectivo y con propina. | La cuenta se cierra, la calculadora muestra el cambio y la mesa queda libre si no tiene otras cuentas. | 3 |
| CP-11 | Resultados en caja y reportes | Revisar el Cuadre de caja, el Historial de ventas y el Dashboard. | La venta aparece con su método de pago y propina; los indicadores se actualizan. | 3 |
| CP-12 | Cierre de caja | Pulsar Cerrar día y abrir el historial de caja. | Se registra el cierre con sus totales y el cuadre vuelve a cero. | 3 |

### Permisos

| ID | Caso | Pasos | Resultado esperado |
| --- | --- | --- | --- |
| CP-13 | Mesero fuera de su sección | Como mesero, abrir `/dashboard`. | Es redirigido al inicio de sesión; no ve el panel. |
| CP-14 | Cajero sin menú, personal ni asistente | Como cajero, revisar el menú lateral y abrir `/dashboard/asistente`. | No aparecen esas secciones y la ruta del asistente no se muestra. |
| CP-15 | Asistente solo para el administrador | Llamar a `POST /api/asistente/consultar` sin token y con el token de un mesero. | Responde `401` y `403`. |

### Asistente de IA

| ID | Caso | Pasos | Resultado esperado | Criterio |
| --- | --- | --- | --- | --- |
| CP-16 | Consulta con datos | Como administrador, consultar un indicador con datos y valor visible en el Dashboard. En la prueba de entrega se consultaron los pedidos activos. | Respuesta en español, con cifras que coinciden con el Dashboard y con los datos de referencia. | 4 |
| CP-17 | Consulta sin datos | Preguntar por un indicador sin datos en el período, como el tiempo de cocina sin pedidos entregados. | Indica que no hay datos, sin inventar cifras. | 4 |
| CP-18 | Pregunta fuera de alcance | Pedir al asistente que cambie un precio o cancele un pedido. | Se niega a hacerlo; no se modifica nada. | 4 |
| CP-19 | Ollama apagado | Detener el contenedor `ollama` y consultar. Luego encenderlo y volver a consultar. | Primero, mensaje de servicio no disponible (`503`) sin afectar al resto de la aplicación; después responde con normalidad sin reiniciar el backend. | 4 |
| CP-20 | Modelo no descargado | Configurar un modelo ausente en Ollama, hacer una consulta y revisar el log del backend. | La API devuelve `503` con un mensaje genérico y el backend registra el comando para descargar el modelo configurado. | 4 |

### Despliegue, migraciones e integración continua

| ID | Caso | Pasos | Resultado esperado | Criterio |
| --- | --- | --- | --- | --- |
| CP-21 | Levantar con Docker Compose | `docker compose up -d --build` con un `.env` válido y descargar el modelo de IA. | Los cuatro servicios quedan en ejecución; `/api/health` responde `{"status":"ok"}`. | 5 |
| CP-22 | Esquema al día | `docker compose exec backend alembic current`. | Indica la última versión, terminada en `(head)`. | 5 |
| CP-23 | Migraciones reversibles | Ejecutar la secuencia de migraciones de la sección anterior sobre una base vacía. | Todos los pasos terminan sin errores y `alembic check` no detecta diferencias. | 5 |
| CP-24 | Datos persistentes | Registrar una venta, ejecutar `docker compose down` y luego `up -d`. | La venta sigue registrada. | 5 |
| CP-25 | Pipeline | Abrir un pull request hacia `develop`. | El workflow de GitHub Actions termina correctamente. | 5 |

## Criterios de aceptación de la versión

La versión de entrega se considera lista cuando:

- Todas las pruebas automatizadas de backend y frontend pasan, o los fallos están documentados con su causa y responsable.
- Todos los casos manuales del flujo principal (CP-01 a CP-12) y de despliegue (CP-21 a CP-25) se cumplen.
- No quedan defectos abiertos que impidan completar los criterios de aceptación 1 a 5.

## Defectos conocidos

| Defecto | Estado |
| --- | --- |
| `test_flujo_estados_pedido` esperaba que se rechazara la transición que usa el botón **Regresar**. | Corregido en el [PR #6](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/6). |
| El nombre de las categorías del menú aparecía recortado en tabletas y computadoras. | Corregido en el commit `9b233b8`. |
| Los endpoints de mesas, cuentas y pedidos no exigen token en el backend ([especificación técnica](especificacion-tecnica.md#limitaciones-conocidas)). | Documentado como limitación de esta versión. |
