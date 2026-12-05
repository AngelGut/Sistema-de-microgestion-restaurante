# RFC 0001: Asistente de inteligencia artificial

- **Estado:** Implementado (pendiente de revisión)
- **Responsables y fecha de decisión:** Brailyn Ramirez — 2026-12-02

## Problema

La administración dispone de indicadores y reportes, pero debe interpretarlos por su cuenta para identificar tendencias y posibles problemas durante el servicio.

## Propuesta

Integrar un asistente para administradores que responda consultas sobre indicadores disponibles y genere resúmenes y recomendaciones en lenguaje natural. El backend calcula las métricas y envía al proveedor únicamente los datos agregados necesarios, junto con el período consultado. La interfaz muestra la respuesta y los datos de referencia (`datos_referencia`) para facilitar su revisión.

En lugar de Ollama, la implementación utiliza **Gemini** a través de su API REST Interactions (`POST https://generativelanguage.googleapis.com/v1beta/interactions`, cabecera `x-goog-api-key` y `store: false`), con el modelo configurable por variable de entorno.

### Configuración e implementación

- **Configuración (`Backend/app/config/settings.py`):** `GEMINI_API_KEY` (vacía por defecto), `GEMINI_MODEL` (configurable por variable de entorno, por defecto `gemini-3.8-flash`) y `GEMINI_TIMEOUT` (`30`). Todas documentadas en `.env.example` (raíz y `Backend/.env.example`) y en `docker-compose.yml`.
- **Base de datos:** no se realizan migraciones ni cambios de esquema (la gestión con Alembic corresponde al RFC 0002, a cargo de otro compañero:Andrea).
- **Backend:**
  - `Backend/app/services/ia_provider.py`: proveedor abstracto (`IAProvider`) e implementación `GeminiProvider` con reintentos ante `429`, `5xx` y errores de red/timeout, sin reintentos ante `400`, `401` o `403`. La clave nunca se registra en logs ni en mensajes de error.
  - `Backend/app/services/asistente_service.py`: construye cifras agregadas reutilizando `reporte_service` (sin datos personales) e incluye `datos_faltantes` cuando faltan datos suficientes.
  - `Backend/app/routers/asistente.py` (registrado en `Backend/main.py`): endpoint `POST /api/asistente/consultar`, solo `admin`, de solo lectura, con entrada `{pregunta (1-500), periodo (hoy|semana|mes)}` y salida `{respuesta, periodo, datos_referencia}`.
- **Frontend:** `Frontend/src/services/asistenteService.js`, `Frontend/src/components/Dashboard/AsistenteView.jsx`, ruta `"asistente"` dentro de `AdminOnlyRoute` en `Frontend/src/components/Dashboard/Dashboard.jsx` e ítem `"Asistente IA"` en `Frontend/src/components/Layout/AdminLayout.jsx` visible solo para `admin`.

## Alcance y límites

- Consultas de solo lectura sobre ventas, productos, tiempos de cocina y cancelaciones, cuando existan datos suficientes.
- Acceso al asistente restringido a administradores y validado en el backend (`require_admin`). Los endpoints de `dashboard` pasaron a aceptar `admin` o `cajero` (`require_admin_o_cajero`) para que el asistente utilice únicamente datos agregados que ya eran visibles para esos roles.
- El asistente no modifica pedidos, precios, usuarios ni caja; sus sugerencias requieren revisión humana.
- No enviar contraseñas, claves ni datos personales innecesarios. Mostrar claramente si faltan datos o el servicio no está disponible.
- El backend sigue siendo la fuente de los cálculos; las respuestas no deben presentar cifras no proporcionadas como hechos.

## Alternativas

1. **Modelo local:** mayor control de los datos, a cambio de requerir recursos y mantenimiento en el equipo.
2. **Servicio externo:** simplifica la operación del modelo, pero requiere evaluar costos, conexión y tratamiento de datos.
3. **Reportes sin IA:** evita la integración y sus riesgos, aunque no ofrece consultas en lenguaje natural.

En la implementación se usó Gemini vía API REST en lugar de Ollama, con el proveedor desacoplado mediante `IAProvider`.

## Riesgos y validación

Las respuestas pueden ser incorrectas o tardar demasiado. Las pruebas automatizadas nuevas (`test_dashboard_permisos`, `test_settings_gemini`, `test_ia_provider`, `test_asistente_service` y `test_asistente_router`) verifican permisos, configuración, reintentos, errores, exclusión de datos sensibles y consultas conocidas usando un proveedor simulado, sin llamar a Gemini real.

### Limitaciones conocidas

- Las fechas del reporte son UTC.
- En el plan gratuito de Gemini, Google puede usar los datos enviados, por lo que no se envían datos personales.
- Cuando hoy no hay ventas, el cambio porcentual puede mostrarse como `-100%` (igual que el dashboard) si el período anterior sí tuvo ventas.

## Decisiones pendientes

Definir criterios medibles de calidad y tiempo de respuesta, evaluar recursos/plan de API para producción y definir con el líder el tratamiento del cambio porcentual cuando hoy no hay ventas (mostrar `-100%` como el dashboard o `"sin datos"`).
