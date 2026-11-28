# ADR 0002: Actualizar pedidos de cocina con WebSocket

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

La cocina y el personal de servicio necesitan conocer los cambios de pedidos durante la operación. El contexto histórico describe la pantalla de cocina y la corrección de la conexión en tiempo real.

## Decisión

Usar WebSocket para comunicar eventos de pedidos entre el servidor y las interfaces conectadas. La API mantiene además los endpoints HTTP para las operaciones del sistema.

## Consecuencias

Las interfaces pueden recibir actualizaciones sin depender exclusivamente de consultas periódicas. La operación requiere mantener y gestionar conexiones WebSocket y contemplar desconexiones; el documento histórico no registra las alternativas comparadas originalmente.

## Evidencia

`Backend/main.py`, `Backend/app/websocket/`, `Frontend/src/services/websocket.js` y [contexto histórico](../proyecto/contexto.md).
