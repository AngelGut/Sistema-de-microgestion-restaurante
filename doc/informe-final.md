# Informe final de gestión de configuración de RestoFlow

| Dato | Detalle |
| --- | --- |
| Asignatura | Software Configuration Management I |
| Proyecto | RestoFlow, sistema de microgestión para restaurantes |
| Modalidad | Opción 1: proyecto integral (Full Stack, inteligencia artificial y DevOps) |
| Integrantes | Ángel D. Gutiérrez, Brailyn Ramírez y Andrea Valecillos |
| Versión entregada | `v1.0.0`, 12 de diciembre de 2026 |
| Repositorio | [AngelGut/Sistema-de-microgestion-restaurante](https://github.com/AngelGut/Sistema-de-microgestion-restaurante) |

## 1. Introducción

RestoFlow es una aplicación web que reúne la operación diaria de un restaurante: mesas y cuentas, pedidos, cocina, cobros, caja, menú, personal y reportes. Se desarrolló inicialmente para el restaurante Vamos Pa' Que Coco y está dirigida a restaurantes pequeños y medianos. La usan cuatro roles: administrador, mesero, cocinero y cajero.

El problema que atiende es la pérdida de información cuando los pedidos, la cocina y los cobros se manejan por separado o de forma manual: se duplican tareas, se demoran los pedidos y la administración no tiene una vista clara de ventas, tiempos y cancelaciones.

Para el proyecto final se eligió la opción 1. En lugar de partir de cero, se tomó la aplicación existente y se evolucionó hasta una versión de entrega aplicando gestión de configuración, contenedores, integración continua y un asistente de inteligencia artificial.

## 2. Objetivos

**Objetivo general.** Evolucionar y desplegar RestoFlow integrando la operación del restaurante con un asistente de IA, bajo prácticas de gestión de configuración, contenedores e integración continua.

**Objetivos específicos y resultado:**

| Objetivo del proyecto | Cómo se cumplió |
| --- | --- |
| Arquitectura integrada de extremo a extremo | Frontend, backend, base de datos y asistente de IA funcionan juntos en Docker Compose. |
| Entornos reproducibles | Dockerfiles por servicio, Docker Compose, variables de entorno con `.env.example` y migraciones versionadas con Alembic. |
| Flujos de entrega automatizados | GitHub Actions valida frontend, backend y migraciones en cada pull request hacia `develop` o `main`. |
| Control de cambios | Cada cambio se propuso en un RFC, se trabajó en su rama y se integró por pull request. |

## 3. Alcance

Incluye el código de frontend y backend, la configuración de contenedores, el workflow de integración continua, las migraciones de base de datos, el asistente de IA y la documentación técnica y de pruebas.

Queda fuera de esta versión el despliegue automático en un servidor. El módulo de inventario existe en el código, pero permanece deshabilitado en la entrega (ver [ADR 0006](adr/0006-inventario-adicional.md)).

## 4. Elementos de configuración

Los elementos de configuración son los artefactos que se identificaron, versionaron y controlaron durante el proyecto.

| Elemento | Ubicación | Descripción |
| --- | --- | --- |
| Código del frontend | `Frontend/` | React, Tailwind CSS y Nginx. Nginx sirve la interfaz y redirige `/api/` y `/ws` al backend. |
| Código del backend | `Backend/` | FastAPI sobre Python 3.12, SQLAlchemy, autenticación JWT y WebSocket para cocina. |
| Esquema de base de datos | `Backend/app/migrations/` | Migraciones Alembic `001` (esquema inicial) y `002` (`categorias.activo`). |
| Dependencias | `Backend/requirements.txt`, `Backend/requirements-ci.lock`, `Frontend/package.json`, `Frontend/package-lock.json` | Versiones fijadas de las librerías; el archivo `.lock` incluye hashes para CI. |
| Contenedores | `Backend/Dockerfile`, `Frontend/Dockerfile`, `docker-compose.yml` | Cuatro servicios: frontend, backend, PostgreSQL 16 y Ollama. |
| Configuración externa | `.env.example`, `Backend/.env.example`, `Frontend/.env.example` | Variables como `DATABASE_URL`, `SECRET_KEY` e `IA_PROVIDER`, sin credenciales en el código. |
| Integración continua | `.github/workflows/ci.yml` | Workflow «Comprobaciones básicas». |
| Asistente de IA | `Backend/app/` (servicio y proveedores de IA) | Ollama con `llama3.2:3b` por defecto; Gemini disponible por configuración. |
| Documentación | `doc/` | RFC, ADR, líneas base, guías de instalación, documentación técnica, plan y evidencias de pruebas. |
| Historial de versiones | `CHANGELOG.md` | Cambios incluidos en cada versión. |

## 5. Estrategia de ramas

Se trabajó con un modelo de ramas de integración:

| Rama | Propósito |
| --- | --- |
| `main` | Versión estable y de entrega. Solo recibe cambios desde `develop` por pull request. |
| `develop` | Rama de integración. Recibe el trabajo de las ramas de funcionalidad. |
| `feature/asistente-ia` | Asistente de IA (RFC 0001). |
| `feature/migraciones-bd` | Migraciones de base de datos y documentación técnica (RFC 0002, 0005 y 0006). |
| `feature/ci-cd` | Integración continua (RFC 0003). |
| `feature/docker` | Verificación y ajustes de Docker (RFC 0004). |

Reglas acordadas:

- Cada RFC tiene su propia rama, y los commits indican el RFC al que corresponden.
- Ningún cambio entra a `develop` ni a `main` sin pull request.
- Cada pull request pasa por las comprobaciones de GitHub Actions antes de integrarse.
- Antes de abrir un pull request, la rama se actualiza con `develop` y se resuelven los conflictos en la rama de funcionalidad.

## 6. Control de cambios

### Proceso

1. **Propuesta:** se redacta un RFC con el problema, la propuesta, el alcance y el plan de verificación.
2. **Decisión:** el equipo revisa el RFC y registra su estado.
3. **Implementación:** se trabaja en la rama del RFC con commits que lo referencian, por ejemplo `RFC 0001: Documentar proveedor Ollama y casos de fallo`.
4. **Revisión e integración:** se abre un pull request hacia `develop`; GitHub Actions ejecuta las comprobaciones y, si pasan, se integra.
5. **Registro:** se actualiza la documentación y, en los hitos, se establece una línea base.

Las decisiones de arquitectura que ya estaban tomadas se registraron como ADR, para distinguirlas de las propuestas de cambio.

### Solicitudes de cambio (RFC)

| RFC | Propuesta | Rama | Responsable | Estado registrado |
| --- | --- | --- | --- | --- |
| [0001](RFC/0001-asistente-inteligencia-artificial.md) | Asistente de inteligencia artificial | `feature/asistente-ia` | Brailyn | Implementado, pendiente de revisión |
| [0002](RFC/0002-migraciones-base-datos.md) | Migraciones de base de datos | `feature/migraciones-bd` | Andrea | Aceptado |
| [0003](RFC/0003-integracion-entrega-continua.md) | Integración y entrega continua | `feature/ci-cd` | Ángel | Propuesto |
| [0004](RFC/0004-verificacion-optimizacion-docker.md) | Verificación y optimización Docker | `feature/docker` | Ángel | Propuesto |
| [0005](RFC/0005-migraciones-en-contenedores.md) | Migraciones en el entorno de contenedores | `feature/migraciones-bd` | Andrea | Aceptado |
| [0006](RFC/0006-validacion-migraciones-ci.md) | Validación de migraciones en integración continua | `feature/migraciones-bd` | Andrea | Aceptado |

Los RFC 0001, 0003 y 0004 están implementados e integrados en `v1.0.0`, pero su estado formal no se actualizó tras la integración. Queda como pendiente registrado en la sección 12.

### Decisiones de arquitectura (ADR)

| ADR | Decisión |
| --- | --- |
| [0001](adr/0001-separacion-frontend-backend.md) | Separar frontend y backend |
| [0002](adr/0002-websocket-cocina.md) | Actualizar pedidos de cocina con WebSocket |
| [0003](adr/0003-acceso-por-roles.md) | Controlar el acceso por roles |
| [0004](adr/0004-docker-compose.md) | Coordinar servicios con Docker Compose |
| [0005](adr/0005-base-datos-por-entorno.md) | Usar PostgreSQL en Docker y SQLite como alternativa local |
| [0006](adr/0006-inventario-adicional.md) | Mantener inventario como módulo adicional |
| [0007](adr/0007-empleado-como-usuario.md) | Integrar los datos del empleado en Usuario |
| [0008](adr/0008-cierre-caja-simple.md) | Utilizar un cierre de caja basado en ventas |

### Pull requests integrados

| PR | Rama de origen | Destino | Contenido |
| --- | --- | --- | --- |
| #1 | `feature/docker` | `develop` | Ajustes y verificación de Docker |
| #3 | `feature/migraciones-bd` | `develop` | Alembic, migraciones `001` y `002`, guía de migraciones, RFC 0005 y 0006 |
| #4 | `codex/linea-base-migraciones` | `develop` | Línea base de migraciones y CI |
| #5 | `develop` | `main` | Integración de la semana 2 |
| #6 | `feature/ci-cd` | `develop` | Pruebas del backend y validación de migraciones en el workflow |
| #2 | `codex/prueba-rfc-0003-ci` | `main` | Prueba del workflow de CI sobre `main` |
| #7 | `feature/asistente-ia` | `develop` | Proveedor Ollama y servicio en Docker Compose |
| #8 | `feature/migraciones-bd` | `develop` | Documentación técnica, guía de uso, plan y evidencias de pruebas |
| #9 | `feature/asistente-ia` | `develop` | Ajustes del asistente y pruebas CP-16 a CP-20 |
| #10 | `codex/evidencias-docker` | `develop` | Evidencias de Docker y línea base `v1.0.0` |
| #11 | `develop` | `main` | Entrega de la versión `v1.0.0` |

## 7. Líneas base

| Línea base | Fecha | Referencia | Contenido |
| --- | --- | --- | --- |
| [Inicial](linea-base/linea-base-inicial.md) | 28 nov. 2026 | `7623950` en `main` | Aplicación existente antes de los cambios del proyecto y tres RFC propuestos. |
| [Semana 2](linea-base/linea-base-semana-2.md) | 4 dic. 2026 | `fe435f8` en `develop` | Primera versión del asistente (Gemini), Alembic y primer workflow de CI para el frontend. |
| [Migraciones y CI](linea-base/linea-base-migraciones-2026-12-05.md) | 5 dic. 2026 | `e5f4c66` en `develop` (PR #3) | Migraciones al iniciar el backend y propuestas de RFC 0005 y 0006. |
| [v1.0.0](linea-base/linea-base-v1.0.0.md) | 12 dic. 2026 | etiqueta `v1.0.0` (`3d3919d`) en `main` | Versión de entrega con Ollama, CI completo, documentación y evidencias. |

Cada línea base registra su referencia exacta en Git, su alcance, las verificaciones realizadas y sus límites. Las anteriores se conservan como registro histórico.

## 8. Versionado y releases

Se usa versionado semántico (`MAYOR.MENOR.PARCHE`). La entrega es `v1.0.0` porque es la primera versión estable y completa del sistema.

- La versión se identifica con la etiqueta Git `v1.0.0` sobre el commit de entrega en `main`.
- El [CHANGELOG](../CHANGELOG.md) resume las funcionalidades, la configuración y las pruebas incluidas.
- Las próximas correcciones subirán el número de parche (`v1.0.1`); las funcionalidades compatibles, el número menor (`v1.1.0`); y los cambios incompatibles, el número mayor (`v2.0.0`).

## 9. Construcción, configuración y entornos

**Contenedores.** `docker compose up -d --build` levanta cuatro servicios:

| Servicio | Imagen o base | Función |
| --- | --- | --- |
| `frontend` | Nginx con la compilación de React | Interfaz web, publicada en el puerto configurado por `APP_PORT` (3000 por defecto). |
| `backend` | Python 3.12 con FastAPI | API REST, WebSocket y aplicación de migraciones al iniciar. Solo accesible dentro de la red de Compose. |
| `postgres` | `postgres:16-alpine` | Base de datos, con volumen `postgres_data`. |
| `ollama` | `ollama/ollama` | Modelo de IA local `llama3.2:3b`, con volumen `ollama_data`. |

**Configuración externa.** Los valores que cambian por entorno se definen en variables (`DATABASE_URL`, `SECRET_KEY`, `IA_PROVIDER`, `APP_PORT`). Los archivos `.env.example` documentan las variables necesarias sin exponer valores reales.

**Migraciones.** Antes del proyecto, el esquema se creaba con `create_all` y un cambio de columna se aplicaba con un `ALTER TABLE` escrito a mano. Ahora Alembic versiona el esquema: el backend aplica las migraciones pendientes al iniciar, y una base creada antes de Alembic se marca con su revisión sin perder datos. El procedimiento y los respaldos están en la [guía de migraciones](instalacion/migraciones.md).

**Entornos.** Docker Compose con PostgreSQL para ejecución completa, y SQLite como alternativa para desarrollo local ([guía de desarrollo local](instalacion/desarrollo-local.md)).

## 10. Integración continua

El workflow [`ci.yml`](../.github/workflows/ci.yml) se ejecuta en cada pull request hacia `develop` o `main` y tiene tres trabajos en paralelo:

| Trabajo | Pasos |
| --- | --- |
| Pruebas y compilación del frontend | `npm ci`, 9 pruebas con Jest y compilación de producción. |
| Pruebas del backend | Instalación de dependencias verificando sus hashes y 98 pruebas con `pytest`. |
| Validar migraciones en PostgreSQL | PostgreSQL 16 temporal, `alembic upgrade head`, `alembic check` para comparar el esquema con los modelos, y reversión y reaplicación de las migraciones. |

La evolución del pipeline quedó registrada en las líneas base: en la semana 2 solo validaba el frontend, y en la versión final incluye backend y migraciones.

## 11. Verificación y auditoría de la entrega

El detalle está en el [plan de pruebas](tecnica/plan-pruebas.md) y en las [evidencias de pruebas](tecnica/evidencias-pruebas.md), con capturas y registros de consola.

| Bloque | Resultado |
| --- | --- |
| Pruebas automatizadas del backend | 98 de 98 aprobadas (PR #9) |
| Pruebas del frontend y compilación | 9 de 9 aprobadas; compilación correcta |
| Migraciones en SQLite y PostgreSQL (CP-23) | Aprobado |
| Flujo principal del restaurante (CP-01 a CP-12) | 12 de 12 aprobados |
| Permisos por rol (CP-13 a CP-15) | 3 de 3 aprobados |
| Asistente de IA con Ollama real (CP-16 a CP-20) | 5 de 5 aprobados |
| Docker Compose, persistencia y pipeline (CP-21, CP-22, CP-24, CP-25) | 4 de 4 aprobados |

**Auditoría de configuración.** Se comprobó que la versión etiquetada corresponde con lo documentado:

- La etiqueta `v1.0.0` apunta al commit de entrega en `main`, integrado por el PR #11 desde `develop`.
- Docker Compose levanta los cuatro servicios documentados y la base queda en la revisión `002 (head)`.
- Los datos de una venta se conservan después de recrear los contenedores.
- Los RFC, ADR y líneas base enlazados en este informe existen en el repositorio en esta versión.

**Defectos encontrados durante las pruebas:**

- Los nombres de categorías del menú se recortaban en la tableta. Se corrigió antes de la entrega.
- La pantalla de cobro muestra pedidos cancelados en el detalle; el total es correcto. Queda documentado para una versión posterior.

## 12. Limitaciones y pendientes

- Algunos endpoints de mesas, cuentas y pedidos no exigen token, y el módulo de caja no valida el rol. Están documentados en la [especificación técnica](tecnica/especificacion-tecnica.md#limitaciones-conocidas).
- La primera consulta a Ollama puede superar el tiempo de espera de Nginx (60 s) mientras el modelo se carga.
- El despliegue automático (entrega continua hasta un servidor) no forma parte de esta versión.
- Actualizar el estado formal de los RFC 0001, 0003 y 0004, que ya están integrados.
- Corregir la visualización de pedidos cancelados en la pantalla de cobro.

## 13. Distribución del trabajo

| Integrante | Responsabilidad | Trazabilidad |
| --- | --- | --- |
| Ángel D. Gutiérrez | Docker Compose, integración continua (backend y migraciones en CI), corrección de la prueba de estados de pedidos, evidencias de Docker, línea base y release `v1.0.0`. | RFC 0003 y 0004 · PR #1, #6, #10 y #11 |
| Brailyn Ramírez | Asistente de IA: interfaz de proveedores, cambio de Gemini a Ollama, manejo de fallos y pruebas con el modelo real. | RFC 0001 · PR #7 y #9 |
| Andrea Valecillos | Migraciones con Alembic y su validación en CI; documentación técnica (arquitectura, API, base de datos, guía de uso) y plan y evidencias de pruebas. | RFC 0002, 0005 y 0006 · PR #3 y #8 |

## 14. Conclusiones y lecciones aprendidas

- **La trazabilidad hace visible el porqué de cada cambio.** Con RFC, ramas por propuesta y commits que los referencian, cualquier cambio de la versión final puede rastrearse hasta su justificación.
- **Las líneas base permiten medir el avance.** Comparar la línea base inicial con `v1.0.0` muestra con precisión qué se agregó, qué se verificó y qué quedó pendiente.
- **Los contenedores eliminan el "en mi máquina funciona".** Docker Compose y la configuración por variables permiten levantar el mismo entorno en cualquier equipo.
- **El esquema de la base de datos también es configuración.** Versionarlo con migraciones evitó cambios manuales y permitió actualizar bases existentes sin perder datos.
- **La integración continua detecta errores antes de integrar.** Durante el proyecto, el pipeline y las pruebas encontraron fallos que se corrigieron antes de llegar a `main`.
- **Documentar los límites es parte de la entrega.** Registrar defectos y pendientes de forma explícita da una visión honesta del estado del sistema y facilita la siguiente versión.
