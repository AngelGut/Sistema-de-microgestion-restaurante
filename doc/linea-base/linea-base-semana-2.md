# Línea base de RestoFlow: semana 2

## Identificación

- **Fecha de registro:** 4 de diciembre de 2026.
- **Referencia:** commit [`fe435f8af3bbd0fff9c1ba0a0450f437ac097407`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/commit/fe435f8af3bbd0fff9c1ba0a0450f437ac097407), en `develop`.
- **Propósito:** registrar el estado integrado del asistente de IA, las migraciones y el primer flujo de integración continua para la semana 2.
- **Etiqueta Git:** no asignada; el identificador del commit es la referencia precisa.

Este documento describe ese commit y se añade posteriormente. La [línea base inicial](linea-base-inicial.md) se conserva como referencia histórica. En el momento de registrar esta línea base, `main` permanece en `ad835a6262899975f8a81f9a1772de14ebee1914`, por lo que todavía no incluye el workflow de CI.

## Alcance de la referencia

La aplicación conserva el frontend React, el backend FastAPI y la configuración Docker Compose con PostgreSQL descritos en la línea base inicial. El inventario sigue deshabilitado en la entrega actual.

Los cambios integrados en `develop` incluyen:

- **RFC 0001 — asistente de IA:** interfaz y endpoint de consulta para administradores, servicio de métricas y proveedor Gemini configurable. El RFC lo describe como implementado y pendiente de revisión; el uso real requiere configurar una clave de API.
- **RFC 0002 — migraciones:** configuración Alembic, migración inicial `001`, migración `002` para `categorias.activo` y aplicación de migraciones al arrancar el backend. El RFC continúa en revisión; la [guía de migraciones](../instalacion/migraciones.md) documenta el procedimiento y los respaldos.
- **RFC 0003 — CI/CD:** primer workflow de GitHub Actions para pull requests hacia `develop` o `main`, con instalación de dependencias, pruebas y compilación del frontend. Es una implementación parcial: el RFC permanece propuesto y no se han incluido pruebas del backend, construcción de imágenes ni despliegue.

## Verificaciones y límites

- En el frontend, `npm test -- --watchAll=false --runInBand` aprobó **9 pruebas**, y `npm run build` terminó correctamente en la revisión local.
- En el backend, las pruebas locales seleccionadas de servicio, proveedor y configuración de IA aprobaron **22 pruebas** con proveedores simulados. No se verificó una consulta real a Gemini: la clave no estaba configurada.
- Con una base SQLite temporal vacía se ejecutaron `alembic upgrade head`, `alembic downgrade -1` y de nuevo `alembic upgrade head` correctamente. Esta revisión no comprobó migraciones en PostgreSQL ni sobre una copia representativa de datos existentes. El RFC 0002 registra verificaciones anteriores adicionales; no se repitieron en esta revisión.
- La suite completa del backend no produjo un resultado concluyente en la revisión local y fue interrumpida. No se realizó una prueba completa del flujo del restaurante ni del despliegue con Docker Compose.
- Al registrar esta línea base, GitHub no mostraba ejecuciones de Actions ni pull requests en el repositorio. El workflow aún necesita una ejecución real y su evidencia; no se ha validado `npm ci` en el runner de GitHub.

Esta línea base identifica el estado del código y las comprobaciones realizadas; no certifica por sí sola que todas las funcionalidades y entornos estén listos para producción.

## Control de cambios posteriores

Los cambios posteriores deben identificarse por sus commits y revisarse en relación con esta referencia. Una siguiente línea base debe indicar su alcance, commit y verificaciones, conservando las anteriores. Antes de aplicar migraciones sobre datos reales, seguir el procedimiento de respaldo documentado.
