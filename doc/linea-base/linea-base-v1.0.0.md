# Línea base e informe de gestión de configuración de RestoFlow v1.0.0

| Dato | Referencia |
| --- | --- |
| Fecha de entrega | 12 de diciembre de 2026 |
| Rama de entrega | `main` |
| Identificador Git | [`v1.0.0`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/tree/v1.0.0) |
| Historial de cambios | [`CHANGELOG.md`](../../CHANGELOG.md) |
| Configuración de ejecución | [Docker Compose y `.env.example`](../instalacion/docker.md) |

## Elementos de configuración

| Elemento | Configuración de la versión |
| --- | --- |
| Frontend | React y Tailwind CSS. Nginx sirve la interfaz y conecta `/api/` y `/ws` con el backend. |
| Backend | FastAPI sobre Python 3.12. La API y sus rutas se describen en la [especificación técnica](../tecnica/especificacion-tecnica.md). |
| Base de datos | PostgreSQL 16 en Compose. Alembic aplica las revisiones `001` y `002`. El esquema queda en `002 (head)`. |
| Asistente de IA | Ollama con `llama3.2:3b` como configuración predeterminada. El backend accede al servicio interno `http://ollama:11434`. El modelo se descarga al preparar el entorno. |
| Persistencia | Volúmenes de Compose para PostgreSQL, modelos de Ollama y archivos de productos. Las variables locales se configuran en `.env`. |
| Documentación | [Índice técnico](../README.md), [guía de uso por rol](../tecnica/guia-uso.md), [plan de pruebas](../tecnica/plan-pruebas.md) y [evidencias](../tecnica/evidencias-pruebas.md). |

## Control de cambios y trazabilidad

Los cambios se integraron por pull request hacia `develop`. El PR de entrega lleva a `main` la versión revisada y la etiqueta `v1.0.0` identifica su commit. GitHub Actions ejecuta el CI para PR hacia ambas ramas.

| Responsable | Aporte | Trazabilidad |
| --- | --- | --- |
| Ángel | CI del backend y migraciones, corrección de la prueba de estados, validación de Docker Compose, persistencia y registro de la versión. | [PR #6](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/6) · [Registro de Docker](../tecnica/evidencias/registros/docker-compose-ed70f8e.txt) |
| Brailyn | Proveedor Ollama, tratamiento de fallos y evidencias con el modelo real. | [PR #7](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/7) · [PR #9](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/9) · [RFC 0001](../RFC/0001-asistente-inteligencia-artificial.md) |
| Andrea | Migraciones y documentación de arquitectura, API, datos, flujos por rol y pruebas funcionales. | [PR #3](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/3) · [PR #8](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/8) · [RFC 0002](../RFC/0002-migraciones-base-datos.md) |

Los [RFC](../RFC/README.md) registran las decisiones del equipo. Se conservan como antecedentes la [línea base inicial](linea-base-inicial.md), la [línea base de la semana 2](linea-base-semana-2.md) y la [línea base de migraciones y CI](linea-base-migraciones-2026-12-05.md).

## Verificación de la entrega

- GitHub Actions aprobó **98 pruebas de backend**, las comprobaciones del frontend y la aplicación, reversión y reaplicación de migraciones en PostgreSQL. [CI del PR #9](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/48926750587)
- Los casos manuales **CP-01 a CP-25** tienen resultados registrados. La evidencia de Compose incluye los cuatro servicios en ejecución, HTTP `200`, Alembic en `002 (head)` y una venta conservada tras recrear los contenedores. [Evidencias de pruebas](../tecnica/evidencias-pruebas.md)
- Las cinco pruebas del asistente con Ollama real incluyen una consulta con datos, una sin datos, rechazo a una solicitud de modificación, indisponibilidad con recuperación y modelo ausente. [Evidencias de Ollama](../tecnica/evidencias-pruebas.md#asistente-de-ia-con-ollama-cp-16-a-cp-20)

## Límites registrados

La [especificación técnica](../tecnica/especificacion-tecnica.md#limitaciones-conocidas) documenta los controles de acceso pendientes en la API y el tiempo de espera de Nginx durante la primera consulta de Ollama. El [registro de defectos](../tecnica/evidencias-pruebas.md#defectos-encontrados) conserva la observación sobre pedidos cancelados en la pantalla de cobro. Para trabajar con datos existentes, se usa la [guía de respaldos y migraciones](../instalacion/migraciones.md).
