# RFC 0004: Verificación y optimización Docker

- **Estado:** Propuesto
- **Responsables y fecha de decisión:** por definir

## Problema

RestoFlow cuenta con Dockerfiles para el backend y el frontend y con Docker Compose para ejecutar ambos servicios junto con PostgreSQL. Se necesita comprobar que esa configuración funcione de manera reproducible y evaluar si admite mejoras útiles para el desarrollo y la demostración.

## Propuesta

Revisar y verificar la configuración Docker existente antes de proponer modificaciones. Registrar los resultados y, si se encuentran problemas u oportunidades de mejora, describirlos con su impacto y la evidencia correspondiente. Aplicar solo los cambios que el equipo decida adoptar y verificar de nuevo su funcionamiento.

## Alcance de la revisión

- Revisar los Dockerfiles, los archivos `.dockerignore`, `docker-compose.yml`, la configuración de Nginx y las guías de instalación.
- Comprobar que las dependencias y variables de entorno necesarias estén documentadas y que no se incluyan credenciales reales en las imágenes o el repositorio.
- Construir las imágenes y levantar frontend, backend y PostgreSQL con Docker Compose; comprobar el estado de los servicios, los logs y la respuesta del frontend y la API.
- Comprobar la aplicación de migraciones y la persistencia de datos tras detener y reiniciar los servicios, usando datos de prueba.
- Revisar posibles mejoras de tamaño de imagen, caché de construcción, tiempos de arranque y claridad de configuración, midiendo antes y después cuando corresponda.
- Revisar que la documentación corresponda a los comandos y resultados observados.

## Alternativas

1. **Mantener la configuración actual:** adecuada si las verificaciones pasan y no se identifican mejoras justificadas.
2. **Aplicar mejoras puntuales:** corregir problemas o reducir costos de construcción y ejecución sin cambiar la arquitectura.
3. **Rediseñar la configuración:** considerar cambios mayores solo si existe una necesidad demostrada y el equipo acuerda su alcance.

## Validación y evidencia

Documentar el entorno, la fecha, el commit probado, los comandos, los resultados y las incidencias. Como mínimo, verificar construcción, arranque, acceso a la aplicación y API, migraciones y persistencia con datos de prueba. Para cada optimización, registrar la medición o problema inicial, el cambio propuesto y el resultado posterior.

### Resultado de la prueba inicial

- **Fecha:** 4 de diciembre de 2026. **Entorno:** Windows con Docker Desktop y Docker Engine 29.8.2. **Commit probado:** `31e8101f6878cc511411de37bd6ba11abf4eb0ef`.
- `docker compose config --quiet`: configuración válida usando una clave temporal de prueba.
- Se construyeron y arrancaron los tres servicios con `docker compose -p codex-restaurante-test -f docker-compose.yml -f compose.codex-test.yml up -d --build`. El archivo adicional temporal cambió los nombres de los contenedores y el puerto a `3301`; el proyecto de Compose aisló los volúmenes de prueba de los existentes. Se retiró el archivo temporal después de la prueba.
- PostgreSQL y el backend alcanzaron el estado saludable; el frontend arrancó y respondió HTTP 200. La ruta `/api/health` respondió `{"status":"ok"}` y `alembic current` en el backend indicó `002 (head)` sobre PostgreSQL.
- Después de comprobarlos, se detuvieron los contenedores de prueba y se conservaron sus volúmenes. La construcción actualizó las etiquetas locales de las imágenes del proyecto.

**Pendiente:** comprobar que los datos persistan tras un reinicio, verificar los flujos funcionales de la aplicación y revisar las demás áreas del alcance. No se midieron ni aplicaron optimizaciones; estas se evaluarán si son necesarias.

No eliminar volúmenes ni utilizar datos reales para pruebas destructivas; antes de actualizar una instalación con datos reales, seguir la [guía de respaldos y migraciones](../instalacion/migraciones.md). No publicar imágenes ni desplegar por el solo hecho de aprobar esta revisión.

## Relación con otros RFC

El [RFC 0002](0002-migraciones-base-datos.md) cubre el versionado de la base de datos. El [RFC 0003](0003-integracion-entrega-continua.md) trata la automatización en GitHub Actions; este RFC se centra en la verificación y posibles mejoras de la configuración Docker.

## Decisiones pendientes

Definir responsables, entorno de prueba, criterios medibles de optimización y cambios que se aceptarán tras la revisión. La existencia de este RFC no implica que Docker ya haya sido validado ni que alguna optimización haya sido aprobada.
