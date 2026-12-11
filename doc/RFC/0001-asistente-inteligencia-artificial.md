# RFC 0001: Asistente de inteligencia artificial

- **Estado:** Implementado (pendiente de revisión)
- **Responsables y fecha de decisión:** Brailyn Ramirez — 2026-12-09

## Problema

La administración dispone de indicadores y reportes, pero debe interpretarlos por su cuenta para identificar tendencias y posibles problemas durante el servicio.

## Propuesta

Integrar un asistente para administradores que responda consultas sobre indicadores disponibles y genere resúmenes y recomendaciones en lenguaje natural. El backend calcula las métricas y envía al proveedor únicamente los datos agregados necesarios, junto con el período consultado. La interfaz muestra la respuesta y los datos de referencia (`datos_referencia`) para facilitar su revisión.

Como proveedor por defecto se implementó **Ollama** en local/Docker (`POST {OLLAMA_URL}/api/chat`, `stream: false`), manteniendo a **Gemini** (`POST https://generativelanguage.googleapis.com/v1beta/interactions`, `store: false`) como proveedor alternativo configurable por entorno (`IA_PROVIDER=gemini`).

### Configuración e implementación

- **Configuración (`Backend/app/config/settings.py`):**
  - `IA_PROVIDER`: `"ollama"` por defecto (soporta `"ollama"` o `"gemini"`).
  - `OLLAMA_URL`: `"http://localhost:11434"` por defecto (`http://ollama:11434` en `docker-compose.yml`).
  - `OLLAMA_MODEL`: `"llama3.2:3b"` por defecto.
  - `OLLAMA_TIMEOUT`: `120` segundos por defecto.
  - `GEMINI_API_KEY` (vacía por defecto), `GEMINI_MODEL` (`"gemini-3.8-flash"`) y `GEMINI_TIMEOUT` (`30`) permanecen disponibles cuando `IA_PROVIDER=gemini`.
  - Variables documentadas en `.env.example` (raíz y `Backend/.env.example`) y en `docker-compose.yml` (que añade el servicio `ollama` según [la guía Docker](../instalacion/docker.md)).
- **Base de datos:** no se realizan migraciones ni cambios de esquema (la gestión con Alembic corresponde al RFC 0002, a cargo de otro compañero: Andrea).
- **Backend:**
  - `Backend/app/services/ia_provider.py`: abstracción `IAProvider`, implementaciones `OllamaProvider` y `GeminiProvider`, y selector `obtener_provider()` según `IA_PROVIDER`.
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

En la implementación actual se usa Ollama como proveedor local por defecto y Gemini opcional vía API REST, con ambos desacoplados mediante `IAProvider`.

## Funcionamiento y casos de fallo

### Flujo normal

1. El administrador envía una pregunta y un período (`hoy`, `semana` o `mes`) a `POST /api/asistente/consultar`.
2. `require_admin` valida el JWT y el rol `admin`.
3. `asistente_service.consultar` calcula las métricas agregadas con `reporte_service`, arma la instrucción de solo lectura y llama a `obtener_provider().generar(...)`.
4. Con `IA_PROVIDER=ollama`, `OllamaProvider` envía `POST {OLLAMA_URL}/api/chat` con `messages` (`system` y `user`) y `stream: false`, extrae `message.content` y el endpoint devuelve `{respuesta, periodo, datos_referencia}` (`200 OK`).

### Descarga del modelo en Docker

El servicio `ollama` persiste los modelos en el volumen `ollama_data` y expone `127.0.0.1:11434:11434` para poder usarse tanto desde el contenedor `backend` como desde `uvicorn` en el host. Para descargar el modelo por defecto:

```powershell
docker compose exec ollama ollama pull llama3.2:3b
```

### Casos de fallo y respuesta del endpoint

- **Ollama no está levantado (conexión rechazada):** `OllamaProvider` captura el error de red sin bloquear con esperas largas y lanza `IAServicioNoDisponibleError`. El endpoint responde **`503`** (`"El servicio de IA no está disponible, intenta de nuevo en unos minutos"`). El resto del sistema sigue operando con normalidad.
- **Modelo no descargado (`404` de Ollama):** `OllamaProvider` no reintenta y lanza `IAServicioNoDisponibleError` indicando el modelo faltante y el comando `docker compose exec ollama ollama pull <modelo>`. El endpoint responde **`503`** con el mensaje seguro en español (sin exponer detalles internos).
- **Timeout por carga del modelo:** cuando la inferencia o primera carga en memoria supera `OLLAMA_TIMEOUT` (`120s`), `OllamaProvider` lanza `IAServicioNoDisponibleError` y el endpoint responde **`503`**.
  - *Riesgo en la cadena de timeouts:* `Backend/Dockerfile` ejecuta `uvicorn` directamente (no hay corte por `gunicorn`), pero `Frontend/nginx.conf` (`location /api/`) no define `proxy_read_timeout`, por lo que Nginx aplica su valor por defecto de **`60s`** frente a `OLLAMA_TIMEOUT=120`. Si la carga inicial del modelo supera 60 segundos a través de Nginx, Nginx devolverá **`504 Gateway Timeout`** antes de que el backend reciba respuesta de Ollama.
- **Falta de memoria (OOM) o error interno `5xx` de Ollama:** `OllamaProvider` realiza hasta 3 intentos con esperas breves (`1s`, `2s`); si el fallo persiste, lanza `IAServicioNoDisponibleError` y el endpoint responde **`503`**.
- **Respuesta vacía o sin `message.content`:** `OllamaProvider` lanza `IARespuestaInvalidaError` y el endpoint responde **`502`** (`"El asistente no pudo generar una respuesta válida"`).
- **`IA_PROVIDER` inválido o `GEMINI_API_KEY` vacía usando `gemini`:** `obtener_provider()` o `GeminiProvider` lanza `IANoConfiguradaError` y el endpoint responde **`503`** (`"El asistente no está configurado"`).

## Riesgos y validación

Las respuestas pueden ser incorrectas o tardar demasiado. Las pruebas automatizadas (`test_dashboard_permisos`, `test_settings_gemini`, `test_ia_provider`, `test_asistente_service` y `test_asistente_router`) verifican permisos, configuración, selección de proveedor, reintentos, errores (`404`, `5xx`, timeout, conexión rechazada, respuesta vacía), exclusión de datos sensibles y consultas conocidas usando `httpx.MockTransport` y un proveedor simulado, sin requerir Ollama real ni acceso a internet.

### Limitaciones conocidas

- Las fechas del reporte son UTC.
- Si se habilita el proveedor opcional Gemini en el plan gratuito, Google puede usar los datos enviados, por lo que nunca se envían datos personales.
- Cuando hoy no hay ventas, el cambio porcentual puede mostrarse como `-100%` (igual que el dashboard) si el período anterior sí tuvo ventas.

## Decisiones pendientes

Definir criterios medibles de calidad y tiempo de respuesta, validar recursos de memoria/CPU en el equipo objetivo para `llama3.2:3b` (y ajuste de `proxy_read_timeout` en Nginx si la carga inicial supera `60s`), y definir con el líder el tratamiento del cambio porcentual cuando hoy no hay ventas (mostrar `-100%` como el dashboard o `"sin datos"`).
