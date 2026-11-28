# Línea base inicial de RestoFlow

## Identificación

- **Fecha de establecimiento:** 28 de noviembre de 2026.
- **Referencia:** commit [`76239508c9914c1d5f6d5a35c324c8f7cba04b47`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/commit/76239508c9914c1d5f6d5a35c324c8f7cba04b47), en `main`.
- **Propósito:** registrar el punto de partida del trabajo futuro propuesto en los RFC. Este documento se añade en un commit posterior y describe la referencia anterior.
- **Etiqueta Git:** no asignada; el identificador del commit es la referencia precisa.

## Alcance de la referencia

El repositorio contiene una aplicación web de microgestión para restaurantes, con frontend React y Tailwind CSS, backend Python y FastAPI, y configuración de Docker Compose para frontend, backend y PostgreSQL. El código incluye flujos para usuarios y roles, mesas, cuentas, productos, pedidos, cocina, cobros, caja y reportes, además de comunicación por WebSocket.

También incluye documentación de instalación, diseños de referencia y tres RFC en estado propuesto: asistente de IA, migraciones de base de datos e integración y entrega continua.

El inventario existe en el código, pero se encuentra deshabilitado en la entrega actual. El proyecto incluye la dependencia Alembic y un archivo inicial de migración; su flujo completo debe revisarse y validarse. Las propuestas de IA y CI/CD no se consideran implementadas por la existencia de sus RFC.

## Verificación al establecerla

- `npm test -- --watchAll=false --runInBand` en `Frontend`: **9 pruebas aprobadas**, correspondientes a utilidades y validadores.
- `pytest -q -p no:cacheprovider` en `Backend`: ejecución interrumpida tras permanecer sin resultados; **no se obtuvo un resultado concluyente**.
- No se realizó en esta revisión una prueba completa del flujo del restaurante ni del despliegue Docker.

Esta línea base identifica el estado del código, no certifica por sí sola que todas las funcionalidades o entornos funcionen correctamente. Antes de una entrega o despliegue se deben completar las verificaciones correspondientes.

## Control de cambios posteriores

Los cambios futuros pueden desarrollarse en ramas creadas desde la versión de integración que acuerde el equipo. Los RFC documentan las propuestas y decisiones; los commits y etiquetas permiten identificar las versiones concretas. Una nueva línea base debe indicar su commit, alcance y verificaciones, conservando este registro como referencia histórica.
