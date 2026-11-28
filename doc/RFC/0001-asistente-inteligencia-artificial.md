# RFC 0001: Asistente de inteligencia artificial

- **Estado:** Propuesto
- **Responsables y fecha de decisión:** por definir

## Problema

La administración dispone de indicadores y reportes, pero debe interpretarlos por su cuenta para identificar tendencias y posibles problemas durante el servicio.

## Propuesta

Integrar un asistente para administradores que responda consultas sobre indicadores disponibles y genere resúmenes y recomendaciones en lenguaje natural. El backend calcularía las métricas y enviaría al proveedor únicamente los datos necesarios, junto con el período consultado. La interfaz mostraría la respuesta y los datos de referencia para facilitar su revisión.

Como punto de partida se propone evaluar Ollama con un modelo local adecuado al equipo de demostración. La elección del modelo, los requisitos del equipo y la calidad de sus respuestas deben probarse antes de aceptar la solución.

## Alcance y límites

- Consultas de solo lectura sobre ventas, productos, tiempos de cocina y cancelaciones, cuando existan datos suficientes.
- Acceso restringido a administradores y validado en el backend.
- El asistente no modifica pedidos, precios, usuarios ni caja; sus sugerencias requieren revisión humana.
- No enviar contraseñas, claves ni datos personales innecesarios. Mostrar claramente si faltan datos o el servicio no está disponible.
- El backend sigue siendo la fuente de los cálculos; las respuestas no deben presentar cifras no proporcionadas como hechos.

## Alternativas

1. **Modelo local:** mayor control de los datos, a cambio de requerir recursos y mantenimiento en el equipo.
2. **Servicio externo:** simplifica la operación del modelo, pero requiere evaluar costos, conexión y tratamiento de datos.
3. **Reportes sin IA:** evita la integración y sus riesgos, aunque no ofrece consultas en lenguaje natural.

## Riesgos y validación

Las respuestas pueden ser incorrectas o tardar demasiado. Se propone probar consultas con resultados conocidos, períodos sin datos y fallos del proveedor; verificar los permisos y contrastar las cifras mostradas con los reportes. Las pruebas automatizadas utilizarían un proveedor simulado.

## Decisiones pendientes

Seleccionar proveedor y modelo, definir consultas iniciales, recursos disponibles, presentación de fuentes y criterios medibles de calidad y tiempo de respuesta.
