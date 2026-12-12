# Especificación técnica

Describe la arquitectura de RestoFlow, sus componentes, la API y el funcionamiento del asistente de inteligencia artificial. El modelo de datos se detalla en [Base de datos](base-datos.md), y la instalación, en las [guías de instalación](../instalacion/docker.md).

## Arquitectura

RestoFlow separa el frontend y el backend ([ADR 0001](../adr/0001-separacion-frontend-backend.md)). En Docker Compose ([ADR 0004](../adr/0004-docker-compose.md)) se ejecutan cuatro servicios:

```mermaid
flowchart LR
    U["Navegador<br/>admin · mesero · cocinero · cajero"] -->|"HTTP :3000"| F

    subgraph Docker Compose
        F["frontend<br/>Nginx + React compilado"]
        B["backend<br/>FastAPI · uvicorn :8000"]
        P[("postgres<br/>PostgreSQL 16")]
        O["ollama<br/>modelo de IA local"]
    end

    F -->|"/api, /media, /ws"| B
    B -->|"SQLAlchemy · Alembic"| P
    B -->|"HTTP /api/chat"| O
```

| Servicio | Imagen | Función | Acceso |
| --- | --- | --- | --- |
| `frontend` | `restaurante-frontend` (Nginx) | Sirve la interfaz compilada y redirige `/api`, `/media` y `/ws` al backend. | Puerto publicado `3000` (`APP_PORT`). |
| `backend` | `restaurante-backend` (Python 3.12) | API REST, WebSocket, lógica de negocio y migraciones. | Solo dentro de la red de Compose (puerto `8000`). |
| `postgres` | `postgres:16-alpine` | Base de datos, con volumen persistente `postgres_data`. | Solo dentro de la red de Compose. |
| `ollama` | `ollama/ollama` | Ejecuta el modelo de IA local, con volumen `ollama_data`. | `127.0.0.1:11434`, solo desde el propio equipo. |

En desarrollo local, el backend se ejecuta con `uvicorn` y SQLite, y el frontend con el servidor de desarrollo de React ([guía](../instalacion/desarrollo-local.md)).

## Componentes

### Frontend (`Frontend/`)

Aplicación React con Tailwind CSS. Cada rol tiene su propia sección, protegida en el navegador según el rol de la sesión:

| Ruta | Roles | Contenido |
| --- | --- | --- |
| `/login` | Todos | Inicio de sesión. |
| `/tablet/*` | `mesero` | Mesas, cuentas, menú, carrito y cobro, pensado para tableta. |
| `/kitchen` | `cocinero` | Pantalla de cocina con los pedidos y sus estados en tiempo real. |
| `/dashboard/*` | `admin`, `cajero` | Panel con indicadores, menú, usuarios, ventas, caja, reportes y asistente de IA. |

`src/services/api.js` envía cada petición a `/api` con el token de sesión en la cabecera `Authorization`. Si el backend responde `401`, cierra la sesión y vuelve a `/login`.

### Backend (`Backend/`)

API con FastAPI organizada por capas:

| Carpeta | Responsabilidad |
| --- | --- |
| `app/routers/` | Endpoints HTTP: validan la entrada, verifican permisos y llaman a los servicios. |
| `app/services/` | Lógica de negocio: pedidos, cuentas, caja, reportes, asistente de IA y proveedores de IA. |
| `app/models/` | Modelos de SQLAlchemy (tablas). |
| `app/schemas/` | Esquemas de Pydantic para entradas y respuestas. |
| `app/config/` | Configuración (`settings.py`) y conexión a la base de datos (`database.py`). |
| `app/migrations/` | Migraciones de Alembic ([RFC 0002](../RFC/0002-migraciones-base-datos.md)). |
| `app/websocket/` | Conexiones WebSocket y difusión de eventos. |
| `tests/` | Pruebas automatizadas con pytest. |

Al iniciar, el backend aplica las migraciones pendientes y crea los datos iniciales: mesas, usuarios, menú y actividad de demostración.

## Autenticación y roles

- El inicio de sesión (`POST /api/auth/login`) devuelve un token JWT firmado con `SECRET_KEY` (HS256), válido por 8 horas.
- Las contraseñas se guardan cifradas con bcrypt.
- Los roles son `admin`, `mesero`, `cocinero` y `cajero` ([ADR 0003](../adr/0003-acceso-por-roles.md)).
- En el backend, los permisos se verifican con dependencias de FastAPI: `get_current_user` (sesión iniciada), `require_admin` y `require_admin_o_cajero`.

## API

Todos los endpoints están bajo `/api`, salvo `/health`, `/media` y `/ws`. En desarrollo local, la documentación interactiva generada por FastAPI está en `http://localhost:8000/docs`.

En la columna **Acceso**: *Pública* no requiere token; *Sesión* requiere cualquier usuario autenticado; *Admin* y *Admin o cajero* requieren esos roles.

### Autenticación

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `POST` | `/api/auth/login` | Pública | Inicia sesión y devuelve el token. |
| `GET` | `/api/auth/me` | Sesión | Datos del usuario autenticado. |

### Mesas y cuentas

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/mesas` | Pública | Lista las mesas. |
| `GET` | `/api/mesas/{mesa_id}` | Pública | Obtiene una mesa. |
| `GET` | `/api/mesas/{mesa_id}/cuentas` | Pública | Cuentas activas de una mesa. |
| `GET` | `/api/cuentas` | Pública | Lista cuentas por estado. |
| `POST` | `/api/cuentas` | Pública | Abre una cuenta. |
| `GET` | `/api/cuentas/{cuenta_id}` | Pública | Obtiene una cuenta con sus pedidos. |
| `PUT` | `/api/cuentas/{cuenta_id}` | Pública | Cambia el nombre de la cuenta. |
| `POST` | `/api/cuentas/{cuenta_id}/cerrar` | Pública | Cierra la cuenta con método de pago y propina. |

### Pedidos

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/pedidos` | Pública | Lista pedidos por estado. |
| `POST` | `/api/pedidos` | Pública | Crea un pedido en una cuenta. |
| `PUT` | `/api/pedidos/{pedido_id}` | Pública | Cambia el estado del pedido. |
| `PUT` | `/api/pedidos/{pedido_id}/editar` | Pública | Corrige un pedido ya enviado. |
| `POST` | `/api/pedidos/{pedido_id}/devolver` | Pública | Devuelve un pedido entregado a cocina. |
| `DELETE` | `/api/pedidos/{pedido_id}` | Pública | Cancela el pedido con un motivo. |

Estados de un pedido y cambios permitidos:

```mermaid
stateDiagram-v2
    [*] --> espera
    espera --> en_proceso
    espera --> entregado
    en_proceso --> entregado
    entregado --> en_proceso
    entregado --> devuelto
    devuelto --> en_proceso
    devuelto --> entregado
    espera --> cancelado
    en_proceso --> cancelado
    entregado --> cancelado
    devuelto --> cancelado
    cancelado --> [*]
```

### Menú: productos, categorías, ingredientes y adicionales

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/productos` | Pública | Productos activos. |
| `GET` | `/api/productos/{producto_id}` | Pública | Producto con ingredientes y adicionales. |
| `GET` | `/api/productos/todos` | Admin | Productos activos e inactivos. |
| `POST` | `/api/productos` | Admin | Crea un producto. |
| `PUT` | `/api/productos/{producto_id}` | Admin | Actualiza un producto. |
| `DELETE` | `/api/productos/{producto_id}` | Admin | Desactiva un producto. |
| `POST` | `/api/productos/{producto_id}/activar` | Admin | Reactiva un producto. |
| `POST` | `/api/productos/{producto_id}/foto` | Admin | Sube la foto del producto. |
| `GET` | `/api/categorias` | Pública | Lista las categorías. |
| `GET` | `/api/categorias/{categoria_id}/productos` | Pública | Productos de una categoría. |
| `POST` | `/api/categorias` | Admin | Crea una categoría. |
| `PUT` | `/api/categorias/{categoria_id}` | Admin | Actualiza una categoría. |
| `DELETE` | `/api/categorias/{categoria_id}` | Admin | Retira la categoría del menú. |
| `GET` | `/api/ingredientes/catalogo` | Admin | Nombres de ingredientes ya usados. |
| `POST` | `/api/productos/{producto_id}/ingredientes` | Admin | Agrega una opción de personalización. |
| `DELETE` | `/api/ingredientes/{ingrediente_id}` | Admin | Elimina una opción de personalización. |
| `GET` | `/api/adicionales/catalogo` | Admin | Nombres de adicionales ya usados. |
| `POST` | `/api/productos/{producto_id}/adicionales` | Admin | Agrega un extra con costo. |
| `DELETE` | `/api/adicionales/{adicional_id}` | Admin | Elimina un extra. |

### Usuarios

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/usuarios` | Admin | Lista los usuarios. |
| `GET` | `/api/usuarios/{usuario_id}` | Admin | Obtiene un usuario. |
| `POST` | `/api/usuarios` | Admin | Crea un usuario. |
| `PUT` | `/api/usuarios/{usuario_id}` | Admin | Actualiza un usuario. |
| `PUT` | `/api/usuarios/{usuario_id}/estado` | Admin | Activa o desactiva un usuario. |

### Indicadores y caja

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/dashboard/resumen` | Admin o cajero | Resumen del período: ventas, transacciones, ticket promedio y tiempos de cocina. |
| `GET` | `/api/dashboard/top-productos` | Admin o cajero | Productos más vendidos. |
| `GET` | `/api/dashboard/cancelaciones` | Admin o cajero | Pedidos cancelados del día. |
| `GET` | `/api/dashboard/tendencia-ventas` | Admin o cajero | Ventas de los últimos 7 días. |
| `GET` | `/api/dashboard/actividad-reciente` | Admin o cajero | Actividad reciente de las mesas. |
| `GET` | `/api/caja/pendiente` | Sesión | Totales pendientes de cierre por método de pago. |
| `POST` | `/api/caja/cerrar` | Sesión | Registra el cierre de caja ([ADR 0008](../adr/0008-cierre-caja-simple.md)). |
| `GET` | `/api/caja/historial` | Sesión | Historial de cierres. |

### Asistente de IA

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `POST` | `/api/asistente/consultar` | Admin | Responde una pregunta sobre los indicadores del período. |

### Otros

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/health` | Estado del servicio; responde `{"status": "ok"}`. En Docker también está disponible como `/api/health`. |
| `GET` | `/media/...` | Archivos subidos, como fotos de productos. |
| `WS` | `/ws` | Canal de eventos en tiempo real. |

## Tiempo real

La cocina y las pantallas de los meseros reciben los cambios de pedidos por WebSocket en `/ws` ([ADR 0002](../adr/0002-websocket-cocina.md)), sin recargar la página. Cada mensaje tiene la forma `{"tipo": ..., "data": ...}`:

| Evento (`tipo`) | Cuándo se envía |
| --- | --- |
| `pedido_creado` | Se crea un pedido. |
| `pedido_actualizado` | Cambia el estado de un pedido o se devuelve a cocina. |
| `pedido_editado` | Se corrige un pedido ya enviado. |
| `pedido_cancelado` | Se cancela un pedido. |

## Asistente de inteligencia artificial

Responde preguntas del administrador sobre los indicadores del restaurante ([RFC 0001](../RFC/0001-asistente-inteligencia-artificial.md)). La IA interpreta datos que calcula el backend; no consulta la base de datos ni puede modificar información.

```mermaid
sequenceDiagram
    actor A as Administrador
    participant F as Frontend
    participant B as Backend
    participant D as Base de datos
    participant O as Ollama
    A->>F: Escribe una pregunta y elige el período
    F->>B: POST /api/asistente/consultar
    B->>D: Calcula los indicadores del período
    B->>O: Envía instrucciones, pregunta e indicadores agregados
    O-->>B: Respuesta en lenguaje natural
    B-->>F: respuesta + datos_referencia
    F-->>A: Muestra la respuesta y los datos usados
```

**Petición:** `pregunta` (texto de 1 a 500 caracteres) y `periodo` (`hoy`, `semana` o `mes`; por defecto, `hoy`).

**Respuesta:** `respuesta` (texto), `periodo` y `datos_referencia`, con los indicadores enviados al modelo: rango de fechas, ventas totales y su variación porcentual, transacciones, ticket promedio, productos más vendidos, tiempos de cocina, cancelaciones, pedidos activos y la lista de datos faltantes.

**Privacidad:** al modelo solo se envían cifras agregadas. No se envían nombres de clientes, datos de empleados ni contraseñas.

**Proveedores:** el código accede a la IA mediante la interfaz `IAProvider` (`app/services/ia_provider.py`). Por defecto se usa `OllamaProvider`, con un modelo local; `GeminiProvider` se mantiene como alternativa (`IA_PROVIDER=gemini`). Las pruebas automatizadas usan un proveedor simulado, sin red ni modelo real.

**Errores:**

| Código | Causa |
| --- | --- |
| `400` | Pregunta o período no válidos. |
| `502` | El modelo devolvió una respuesta vacía o no válida. |
| `503` | Ollama no responde, excede el tiempo de espera, falla después de tres intentos o el modelo no está descargado. La API devuelve un mensaje genérico. Si falta el modelo, el backend registra el comando de descarga. |

## Configuración

Las variables se definen en el archivo `.env` de la raíz a partir de `.env.example`; nunca se suben al repositorio.

| Variable | Uso | Valor de ejemplo |
| --- | --- | --- |
| `SECRET_KEY` | Firma de los tokens JWT. Obligatoria en Docker Compose. | Clave larga y aleatoria |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Base de datos de Docker Compose. | `restaurante_db`, `restaurante` |
| `DATABASE_URL` | Conexión del backend. Compose la construye a partir de las variables de PostgreSQL; sin ella se usa SQLite. | — |
| `CORS_ORIGINS`, `ALLOWED_HOSTS` | Orígenes y hosts permitidos. | `http://localhost:3000` |
| `APP_PORT` | Puerto publicado del frontend. | `3000` |
| `IA_PROVIDER` | Proveedor de IA: `ollama` o `gemini`. | `ollama` |
| `OLLAMA_MODEL`, `OLLAMA_TIMEOUT` | Modelo de Ollama y tiempo de espera en segundos. | `llama3.2:3b`, `120` |
| `OLLAMA_URL` | Dirección de Ollama. En Compose es fija: `http://ollama:11434`. | `http://localhost:11434` |
| `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT` | Solo si se usa Gemini. | — |
| `DOCKERHUB_USERNAME`, `IMAGE_TAG` | Nombre y versión de las imágenes. | `1.0.0` |

## Limitaciones conocidas

- Los endpoints de mesas, cuentas y pedidos no exigen token en el backend; el acceso por rol se controla en el frontend. Los endpoints de caja exigen sesión, pero no verifican el rol.
- El módulo de inventario (`insumos`) existe en el código y en la base de datos, pero su API no está habilitada en esta versión.
- El modelo `llama3.2:3b` en CPU puede tardar varios segundos y redactar con menos precisión que un modelo mayor. Nginx corta las peticiones que tardan más de 60 segundos, lo que puede afectar a la primera consulta mientras se carga el modelo.
