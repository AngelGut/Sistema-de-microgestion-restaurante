# ADR 0007: Integrar los datos del empleado en Usuario

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

El sistema necesita guardar tanto el acceso como datos de personal para quienes trabajan en el restaurante.

## Decisión

Ampliar el modelo `Usuario` con datos de empleado, como documento de identidad, teléfono, dirección y fecha de ingreso, en vez de crear una tabla `Empleado` separada.

## Consecuencias

Se evita mantener dos entidades separadas para este alcance, a cambio de vincular la ficha de personal al usuario. Si posteriormente se requiere registrar empleados sin acceso o múltiples relaciones laborales, se deberá revisar esta decisión y su migración de datos.

## Evidencia

`Backend/app/models/usuario.py` y [contexto histórico, fase 2](../proyecto/contexto.md). El contexto registra la decisión de alcance, pero no una evaluación detallada de alternativas.
