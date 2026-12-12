# Historial de versiones de RestoFlow

## v1.0.0 · 12 de diciembre de 2026

Primera versión etiquetada de RestoFlow.

### Funcionalidades

- Gestión de mesas, cuentas, menú, pedidos, devoluciones y cancelaciones. La pantalla de cocina recibe actualizaciones por WebSocket.
- Cobro, cuadre de caja e historial de ventas. El panel reúne indicadores y el asistente de IA está disponible para administradores.
- Ollama es el proveedor predeterminado del asistente, con el modelo local `llama3.2:3b`. Gemini está disponible por configuración.

### Configuración y pruebas

- Docker Compose ejecuta el frontend, el backend, PostgreSQL 16 y Ollama. Los datos de PostgreSQL y los modelos de Ollama se guardan en volúmenes.
- Alembic lleva el esquema a la revisión `002`. GitHub Actions ejecuta las pruebas y la compilación del frontend, `pytest` y la validación de migraciones en PostgreSQL.
- La prueba de estados de pedidos cubre el botón **Regresar** y las transiciones inválidas. Las categorías del menú pueden mostrar sus nombres completos.
- Se documentaron la arquitectura, los endpoints, el esquema de base de datos, la instalación, los flujos por rol y las evidencias de pruebas.

[Línea base e informe de configuración](doc/linea-base/linea-base-v1.0.0.md) · [Guía de instalación](doc/instalacion/docker.md) · [Evidencias](doc/tecnica/evidencias-pruebas.md)
