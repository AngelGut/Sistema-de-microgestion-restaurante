# ADR 0006: Mantener inventario como módulo adicional

- **Estado:** Vigente para la entrega actual.
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

Se desarrolló una funcionalidad de inventario basada en catálogo y stock manual. El contexto del proyecto recoge la decisión de ofrecer inventario como módulo separado.

## Decisión

Conservar el código de inventario, pero mantenerlo deshabilitado en la entrega actual: su router no está registrado y su acceso se retiró del flujo activo. Los ingredientes y adicionales utilizados para personalizar productos se mantienen como una funcionalidad independiente.

## Consecuencias

El módulo se puede retomar sin reconstruirlo desde cero, pero su reactivación requiere revisar y probar backend, interfaz y datos. El stock descrito en el contexto es manual: no implica recetas ni descuento automático por ventas.

## Evidencia

`Backend/main.py` y [contexto histórico, fase 4](../proyecto/contexto.md).
