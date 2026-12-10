# RFC 0002: Migraciones de base de datos

- **Estado:** Aceptado
- **Responsables y fecha de decisión:** equipo del proyecto, 10 de diciembre de 2026
- **Implementación:** rama `feature/migraciones-bd`

## Problema

Los modelos cambian con el desarrollo y la creación automática de tablas no actualiza por sí sola las tablas existentes. Se necesita un procedimiento reproducible para aplicar cambios de esquema y conservar los datos.

## Situación actual

El proyecto incluye Alembic entre sus dependencias y una versión inicial en `Backend/app/migrations/versions/`. Antes de adoptar un flujo de migraciones se debe revisar su contenido y comprobar cómo se ejecuta sobre las bases existentes. La presencia de esos archivos no demuestra que el proceso completo esté configurado o validado.

> Esta sección describe el estado previo a la implementación. Al revisarlo se confirmó que `001_initial.py` estaba vacío y que no existían `alembic.ini` ni `env.py`; el esquema se creaba con `create_all` y la columna `categorias.activo` se agregaba con un `ALTER TABLE` manual en `init_db()`.

## Propuesta

Evaluar y completar un flujo con Alembic que permita versionar el esquema, aplicar cambios de forma ordenada y documentar el procedimiento de actualización. El proceso debe contemplar PostgreSQL en Docker y SQLite en desarrollo local, con pruebas para las diferencias entre ambos.

Antes de adoptar la primera versión como referencia, identificar el estado de las bases existentes y definir cómo alinearlas sin perder información. Documentar respaldos y recuperación antes de aplicar cambios a datos reales.

## Alternativas

1. **Alembic:** aprovecha la dependencia y la migración presentes, pero necesita configuración, revisión y pruebas.
2. **Scripts SQL manuales:** ofrecen control directo, aunque requieren gestionar el orden y las diferencias entre motores.
3. **Recrear tablas:** puede servir para datos de prueba descartables, pero no es una estrategia adecuada para conservar datos existentes.

## Implementación

La implementación se desarrolló en la rama `feature/migraciones-bd` y se integró en `develop` y `main` mediante el pull request #3.

- **Configuración:** `Backend/alembic.ini` y `Backend/app/migrations/env.py`. La conexión se toma de `DATABASE_URL`, con SQLite local como alternativa, igual que la aplicación; no hay credenciales en los archivos.
- **Línea base `001`:** esquema existente antes de adoptar Alembic.
- **Migración `002`:** agrega `categorias.activo` con valor por defecto verdadero y reemplaza el `ALTER TABLE` manual.
- **Ejecución:** `init_db()` aplica las migraciones pendientes al iniciar el backend, tanto en local como en Docker.
- **Bases existentes:** si no tienen la tabla `alembic_version`, se marcan con la versión que corresponde a su esquema (`001` o `002`) y luego se actualizan, sin recrear tablas ni eliminar datos.
- **Procedimiento:** comandos, creación de migraciones, respaldo y recuperación en la [guía de migraciones](../instalacion/migraciones.md).

### Validación realizada

En SQLite y en PostgreSQL 16:

- `alembic upgrade head`, `alembic downgrade base` y de nuevo `upgrade head` desde una base vacía.
- `alembic check` sin diferencias entre las migraciones y los modelos.
- Arranque del backend con una base nueva, con bases existentes creadas antes de Alembic (con y sin `categorias.activo`) y en un segundo arranque; los datos existentes se conservaron y el inicio de sesión respondió correctamente.
- Respaldo y restauración de PostgreSQL con `pg_dump` y `psql`.
- `pytest`: mismo resultado que antes del cambio (18 pruebas aprobadas y 1 fallida, `test_flujo_estados_pedido`, ajena a la base de datos).

Pendiente: ejecutar la validación de migraciones en el pipeline de integración continua ([RFC 0003](0003-integracion-entrega-continua.md)) y confirmarla con Docker Compose.

## Riesgos y validación

Una migración incorrecta puede afectar datos o dejar la base en un estado incompatible. Se propone probar desde una base vacía y desde una copia representativa de una base existente; verificar esquema y datos después de actualizar y ensayar la recuperación desde un respaldo.

## Decisiones pendientes

Resueltas en la implementación: línea base (`001`) y ubicación y ejecución de Alembic.

Pendientes: política de reversión en entornos con datos reales, quién autoriza las migraciones en producción y frecuencia de los respaldos.
