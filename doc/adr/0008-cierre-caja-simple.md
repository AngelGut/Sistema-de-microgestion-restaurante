# ADR 0008: Utilizar un cierre de caja basado en ventas

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

El personal necesita consultar y registrar los importes de cuentas pagadas durante un período de operación.

## Decisión

Utilizar un reporte de cierre que agrega las cuentas cerradas desde el cierre anterior, agrupadas por método de pago, y registra las propinas. El alcance documentado no incluye apertura de caja, conteo físico de efectivo ni cálculo de descuadre.

## Consecuencias

El sistema ofrece un resumen de ventas y propinas sin implementar el ciclo completo de control de efectivo. El total registrado no sustituye un arqueo físico; si se necesita conciliación, habrá que definir las reglas y cambios de datos correspondientes.

## Evidencia

`Backend/app/services/cierre_caja_service.py` y [contexto histórico, fases 3 y 5](../proyecto/contexto.md).
