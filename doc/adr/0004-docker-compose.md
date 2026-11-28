# ADR 0004: Coordinar servicios con Docker Compose

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

La aplicación necesita ejecutar una interfaz, una API y una base de datos con configuración y comunicación conocidas.

## Decisión

Definir en Docker Compose los servicios de frontend, backend y PostgreSQL. La configuración establece dependencias y verificaciones de disponibilidad, y utiliza volúmenes para los datos de PostgreSQL y los archivos multimedia del backend.

## Consecuencias

El entorno puede levantarse desde una configuración común, pero requiere Docker y una gestión adecuada de variables, secretos, respaldos y volúmenes. Docker Compose describe el entorno contenerizado; por sí solo no define si se ejecutará en una laptop local o en un servidor remoto.

## Evidencia

`docker-compose.yml` y [guía Docker](../instalacion/docker.md). No se conserva una comparación formal de las alternativas originales.
