# RFC 0002: Migraciones de base de datos

- **Estado:** Propuesto
- **Responsables y fecha de decisión:** por definir

## Problema

Los modelos cambian con el desarrollo y la creación automática de tablas no actualiza por sí sola las tablas existentes. Se necesita un procedimiento reproducible para aplicar cambios de esquema y conservar los datos.

## Situación actual

El proyecto incluye Alembic entre sus dependencias y una versión inicial en `Backend/app/migrations/versions/`. Antes de adoptar un flujo de migraciones se debe revisar su contenido y comprobar cómo se ejecuta sobre las bases existentes. La presencia de esos archivos no demuestra que el proceso completo esté configurado o validado.

## Propuesta

Evaluar y completar un flujo con Alembic que permita versionar el esquema, aplicar cambios de forma ordenada y documentar el procedimiento de actualización. El proceso debe contemplar PostgreSQL en Docker y SQLite en desarrollo local, con pruebas para las diferencias entre ambos.

Antes de adoptar la primera versión como referencia, identificar el estado de las bases existentes y definir cómo alinearlas sin perder información. Documentar respaldos y recuperación antes de aplicar cambios a datos reales.

## Alternativas

1. **Alembic:** aprovecha la dependencia y la migración presentes, pero necesita configuración, revisión y pruebas.
2. **Scripts SQL manuales:** ofrecen control directo, aunque requieren gestionar el orden y las diferencias entre motores.
3. **Recrear tablas:** puede servir para datos de prueba descartables, pero no es una estrategia adecuada para conservar datos existentes.

## Riesgos y validación

Una migración incorrecta puede afectar datos o dejar la base en un estado incompatible. Se propone probar desde una base vacía y desde una copia representativa de una base existente; verificar esquema y datos después de actualizar y ensayar la recuperación desde un respaldo.

## Decisiones pendientes

Definir la línea base de cada entorno, la ubicación y ejecución de Alembic, la política de reversión y quién autoriza las migraciones en producción.
