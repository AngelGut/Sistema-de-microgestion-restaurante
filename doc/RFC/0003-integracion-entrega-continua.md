# RFC 0003: Integración y entrega continua

- **Estado:** Propuesto
- **Responsables y fecha de decisión:** por definir

## Problema

Comprobar cambios y preparar entregas manualmente puede producir resultados inconsistentes y permitir que errores lleguen a la rama principal.

## Propuesta

Crear flujos de GitHub Actions que, en cada pull request y según las ramas acordadas, instalen dependencias, ejecuten las pruebas disponibles del backend y frontend, compilen el frontend y construyan las imágenes Docker. El flujo debe informar claramente qué verificación falló.

Como etapa posterior, evaluar la publicación de imágenes versionadas y el despliegue al entorno de demostración. La publicación y el despliegue requieren definir previamente el destino, los permisos y si serán automáticos o manuales; no se consideran implementados por este RFC.

## Alternativas

1. **GitHub Actions:** se integra con el repositorio y centraliza las comprobaciones, con límites y configuración propios de la plataforma.
2. **Otra plataforma de CI:** puede ajustarse a otras necesidades, pero añade infraestructura o integración adicional.
3. **Verificaciones manuales:** son simples para comenzar, pero dependen de que cada integrante las ejecute de forma consistente.

## Riesgos y validación

Las pruebas pueden ser inestables, incompletas o depender de servicios externos. Se propone utilizar datos de prueba y proveedores simulados cuando corresponda, mantener credenciales en secretos de GitHub y limitar los permisos del flujo. Para validar la propuesta, ejecutar el flujo tanto con cambios correctos como con una prueba deliberadamente fallida en un entorno de prueba y comprobar que el resultado se refleje en el pull request.

## Decisiones pendientes

Definir ramas y eventos, pruebas mínimas obligatorias, protección de la rama principal, registro de imágenes, política de versiones, destino de despliegue y controles de aprobación.
