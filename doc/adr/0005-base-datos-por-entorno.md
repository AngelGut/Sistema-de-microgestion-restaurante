# ADR 0005: Usar PostgreSQL en Docker y SQLite como alternativa local

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

La aplicación necesita persistencia tanto en el entorno contenerizado como durante el desarrollo y las pruebas.

## Decisión

Configurar PostgreSQL para el entorno Docker Compose y permitir SQLite como alternativa local cuando no se establezca `DATABASE_URL`. Las pruebas incluyen una base SQLite en memoria.

## Consecuencias

SQLite facilita ciertos escenarios locales y de pruebas, mientras que Compose ejecuta PostgreSQL con almacenamiento persistente. Las diferencias entre motores requieren validar migraciones y comportamiento también en PostgreSQL; una prueba en SQLite no garantiza compatibilidad completa. La selección y el funcionamiento de las migraciones se tratarán en el [RFC 0002](../RFC/0002-migraciones-base-datos.md).

## Evidencia

`docker-compose.yml`, `Backend/app/config/database.py` y `Backend/tests/conftest.py`. Los motivos originales de elección no están documentados en detalle.
