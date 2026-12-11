# RFC 0003: Integración y entrega continua

- **Estado:** Propuesto
- **Responsables y fecha de decisión:** por definir

## Problema

Comprobar cambios y preparar entregas manualmente puede producir resultados inconsistentes y permitir que errores lleguen a la rama principal.

## Propuesta

Crear flujos de GitHub Actions que, en cada pull request y según las ramas acordadas, instalen dependencias, ejecuten las pruebas disponibles del backend y frontend, compilen el frontend y construyan las imágenes Docker. El flujo debe informar claramente qué verificación falló.

Como etapa posterior, evaluar la publicación de imágenes versionadas y el despliegue al entorno de demostración. La publicación y el despliegue requieren definir previamente el destino, los permisos y si serán automáticos o manuales; no se consideran implementados por este RFC.

## Avance de la implementación

El archivo `.github/workflows/ci.yml` define un flujo básico para pull requests hacia `develop` o `main`: instala las dependencias del frontend, ejecuta sus pruebas y compila la aplicación. El workflow está incorporado en ambas ramas.

En la revisión local se aprobaron 9 pruebas del frontend y su compilación. Al documentar este avance aún no se había obtenido una ejecución del workflow en GitHub Actions ni evidencia de un pull request; los resultados locales no sustituyen esa validación.

Quedan pendientes la verificación del flujo en GitHub, la automatización de pruebas del backend y la construcción de imágenes Docker. La publicación de imágenes y el despliegue continúan como una etapa posterior por decidir. La revisión de la configuración Docker se propone en el [RFC 0004](0004-verificacion-optimizacion-docker.md).

## Cómo comprobar el flujo en GitHub

1. Abrir o actualizar un pull request hacia `develop` o `main`.
2. Revisar la sección **Checks** del pull request o la pestaña **Actions** del repositorio.
3. Abrir la ejecución de **Comprobaciones básicas** y revisar la instalación de dependencias, las pruebas y la compilación del frontend.

La ejecución en GitHub confirma únicamente las comprobaciones incluidas en el workflow; las pruebas del backend, las imágenes Docker y el despliegue siguen pendientes.

## Alternativas

1. **GitHub Actions:** se integra con el repositorio y centraliza las comprobaciones, con límites y configuración propios de la plataforma.
2. **Otra plataforma de CI:** puede ajustarse a otras necesidades, pero añade infraestructura o integración adicional.
3. **Verificaciones manuales:** son simples para comenzar, pero dependen de que cada integrante las ejecute de forma consistente.

## Riesgos y validación

Las pruebas pueden ser inestables, incompletas o depender de servicios externos. Se propone utilizar datos de prueba y proveedores simulados cuando corresponda, mantener credenciales en secretos de GitHub y limitar los permisos del flujo. Para validar la propuesta, ejecutar el flujo tanto con cambios correctos como con una prueba deliberadamente fallida en un entorno de prueba y comprobar que el resultado se refleje en el pull request.

## Decisiones pendientes

El flujo inicial contempla pull requests hacia `develop` y `main`. Quedan por definir las pruebas mínimas obligatorias, la protección de la rama principal, el registro de imágenes, la política de versiones, el destino de despliegue y los controles de aprobación.
