# ADR 0001: Separar frontend y backend

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

RestoFlow necesita interfaces para los distintos roles y un servidor que gestione reglas de negocio, persistencia y comunicación entre clientes.

## Decisión

Organizar la interfaz web en `Frontend/`, con React y Tailwind CSS, y la API y lógica de negocio en `Backend/`, con Python y FastAPI. El frontend se comunica con el backend mediante la API y WebSocket. Ambos pueden ejecutarse como servicios separados con Docker Compose.

## Consecuencias

La interfaz y el servidor pueden desarrollarse y desplegarse por separado, pero requieren mantener compatibles sus contratos y configuración de comunicación. El repositorio no registra una comparación original de tecnologías, por lo que no se atribuyen motivos específicos a la elección de React o FastAPI.

## Evidencia

`Frontend/package.json`, `Backend/main.py`, `docker-compose.yml` y [contexto histórico](../proyecto/contexto.md).
