# Línea base de RestoFlow: migraciones y CI

## Identificación

- **Fecha de registro:** 5 de diciembre de 2026.
- **Referencia:** commit [`e5f4c662c6cd1a6edeff71fd158a8dee3d6c5290`](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/commit/e5f4c662c6cd1a6edeff71fd158a8dee3d6c5290), integrado en `develop` mediante el [pull request #3](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/pull/3).
- **Propósito:** registrar el estado posterior a la integración de las propuestas de migraciones en contenedores y su validación en CI.
- **Etiqueta Git:** no asignada. Este documento se añade posteriormente al commit de referencia.

Se conservan la [línea base inicial](linea-base-inicial.md) y la [línea base de semana 2](linea-base-semana-2.md) como registros históricos.

## Alcance

La referencia incorpora los cambios anteriores de RestoFlow, incluidos el asistente de IA, Alembic y el flujo básico del frontend descritos en la línea base de semana 2. También incluye:

- **RFC 0004 — Docker:** documentación de la prueba inicial de Docker Compose.
- **RFC 0005 — migraciones en contenedores:** propuesta para mantener la aplicación de migraciones al iniciar el backend y documentar la verificación y los respaldos. El RFC permanece propuesto.
- **RFC 0006 — validación de migraciones en CI:** propuesta de un trabajo con PostgreSQL para comprobar migraciones y modelos. El RFC permanece propuesto; ese trabajo aún no está implementado en GitHub Actions.

## Verificaciones y límites

- El [workflow del pull request #3](https://github.com/AngelGut/Sistema-de-microgestion-restaurante/actions/runs/47523396255) completó correctamente la instalación de dependencias, las pruebas y la compilación del frontend en GitHub Actions.
- El RFC 0005 recoge la prueba inicial del RFC 0004: `alembic current` mostró `002 (head)` en PostgreSQL con Docker Compose. No se repitió esa prueba para este registro.
- La línea base de semana 2 conserva los resultados y límites de las pruebas locales anteriores, incluida la falta de un resultado concluyente de la suite completa del backend.
- La validación de migraciones en CI, las pruebas del backend en el workflow, la construcción de imágenes en CI y el despliegue siguen pendientes. No se verificaron en este registro la conservación de datos de un volumen existente ni la restauración de un respaldo.

Esta línea base identifica una referencia y sus evidencias; no certifica que el sistema esté listo para producción. Antes de aplicar migraciones a datos reales, seguir la [guía de migraciones y respaldos](../instalacion/migraciones.md).
