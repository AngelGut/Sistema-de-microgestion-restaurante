# ADR 0003: Controlar el acceso por roles

- **Estado:** Vigente
- **Registro:** retrospectivo; fecha y responsables de la decisión original no registrados.

## Contexto

Los miembros del restaurante realizan tareas diferentes y necesitan acceder a interfaces y funciones acordes con sus responsabilidades.

## Decisión

Identificar a los usuarios mediante los roles de administrador, mesero, cocinero y cajero, y usar esos roles para orientar el acceso a las funciones del sistema.

## Consecuencias

Se pueden diferenciar los recorridos de trabajo, pero los permisos deben mantenerse coherentes entre frontend y backend y verificarse al añadir funciones. La existencia de roles no demuestra por sí sola que cada endpoint esté correctamente protegido; se requiere validar los permisos en pruebas.

## Evidencia

`Backend/app/models/usuario.py`, `Frontend/src/utils/constants.js` y [contexto histórico](../proyecto/contexto.md).
