# Registros de decisiones de arquitectura (ADR)

Estos documentos reúnen decisiones ya reflejadas en el proyecto. Son **retrospectivos**: registran la evidencia disponible hoy y no atribuyen fechas, responsables ni alternativas que no consten en las fuentes. Su estado describe la decisión documentada; no certifica el funcionamiento de la implementación.

| ADR | Decisión | Estado |
| --- | --- | --- |
| [0001](0001-separacion-frontend-backend.md) | Separar frontend y backend | Vigente |
| [0002](0002-websocket-cocina.md) | Actualizar pedidos de cocina con WebSocket | Vigente |
| [0003](0003-acceso-por-roles.md) | Controlar el acceso por roles | Vigente |
| [0004](0004-docker-compose.md) | Coordinar servicios con Docker Compose | Vigente |
| [0005](0005-base-datos-por-entorno.md) | Usar PostgreSQL en Docker y SQLite como alternativa local | Vigente |
| [0006](0006-inventario-adicional.md) | Mantener inventario como módulo adicional | Vigente |
| [0007](0007-empleado-como-usuario.md) | Integrar los datos del empleado en Usuario | Vigente |
| [0008](0008-cierre-caja-simple.md) | Utilizar un cierre de caja basado en ventas | Vigente |

Si una decisión cambia, se debe conservar el registro histórico y enlazarlo con el ADR que lo reemplaza. Los [RFC](../RFC/README.md) documentan propuestas pendientes de decisión.
