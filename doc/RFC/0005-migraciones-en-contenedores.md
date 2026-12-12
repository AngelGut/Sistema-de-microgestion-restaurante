# RFC 0005: Migraciones en el entorno de contenedores

- **Estado:** Aceptado
- **Responsables y fecha de decisión:** equipo del proyecto, 10 de diciembre de 2026
- **Relacionado con:** [RFC 0002](0002-migraciones-base-datos.md), [RFC 0004](0004-verificacion-optimizacion-docker.md) y [ADR 0004](../adr/0004-docker-compose.md)

## Problema

El entorno de Docker Compose ejecuta PostgreSQL con un volumen persistente. Cuando se publica una nueva versión del backend, la base existente debe recibir los cambios de esquema antes de que la aplicación la use; de lo contrario, el backend puede fallar al consultar columnas o tablas que no existen. También se necesita un procedimiento conocido para respaldar los datos antes de actualizar.

## Situación actual

Con la implementación del RFC 0002, `init_db()` aplica las migraciones pendientes cada vez que arranca el backend. En Compose, el backend espera a que PostgreSQL responda (`depends_on` con `condition: service_healthy`) y recibe la conexión por la variable `DATABASE_URL`, construida a partir de los valores del archivo `.env`. El `Dockerfile` del backend copia `alembic.ini` y la carpeta `app/migrations`, por lo que la imagen ya contiene todo lo necesario.

La prueba inicial del [RFC 0004](0004-verificacion-optimizacion-docker.md) levantó los servicios con Docker Compose y `alembic current` en el backend indicó `002 (head)` sobre PostgreSQL. Este RFC no repite esa verificación general de Docker: se centra en cómo y cuándo se aplican las migraciones en los contenedores.

## Propuesta

1. **Mantener la aplicación de migraciones al iniciar el backend** como mecanismo predeterminado del entorno de demostración: no requiere pasos manuales y aplica el mismo flujo en local y en Docker.
2. **Conservar `DATABASE_URL` como única fuente de conexión** para la aplicación y para Alembic, definida fuera del código mediante `.env` y Compose.
3. **Documentar la verificación** del esquema en el contenedor (`docker compose exec backend alembic current`) y el **respaldo previo** con `pg_dump`, descritos en la [guía de migraciones](../instalacion/migraciones.md).
4. **Revisar el mecanismo** si el backend llega a ejecutarse con varias réplicas: en ese caso, las migraciones deberían ejecutarse en un paso único antes de iniciar las instancias.

## Alternativas

1. **Aplicar al iniciar el backend (propuesta):** sencillo y automático; con varias réplicas, más de una podría intentar migrar al mismo tiempo.
2. **Comando en el `Dockerfile`** (`alembic upgrade head && uvicorn ...`): separa la migración del código de la aplicación, pero solo funciona dentro del contenedor y no al ejecutar el backend en local.
3. **Servicio de migración en Compose** que se ejecuta una vez antes del backend: adecuado para varias réplicas, a cambio de un servicio adicional y más configuración.
4. **Ejecución manual:** da control total, pero depende de que alguien recuerde hacerlo en cada actualización.

## Riesgos y validación

Una migración que falla puede impedir que el backend inicie; el error queda en `docker compose logs backend` y la base conserva la versión anterior. Antes de actualizar una instalación con datos reales se debe crear un respaldo.

Para validar la propuesta: levantar el entorno con un volumen vacío y comprobar que `alembic current` termina en `(head)` (comprobado en la prueba inicial del RFC 0004); repetir con un volumen que ya contenga datos y verificar que se conservan; y ensayar la restauración desde un respaldo.

## Decisiones pendientes

Confirmar si el entorno de entrega usará una o varias réplicas del backend, quién autoriza las actualizaciones con datos reales y dónde se guardarán los respaldos.
