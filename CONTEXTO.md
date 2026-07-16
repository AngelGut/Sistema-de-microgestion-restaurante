# Contexto del proyecto — Vamos Pa' Que Coco

> Documento de continuidad. Léelo primero en la próxima sesión para retomar sin perder el hilo.

## Qué es esto

Sistema de microgestión de restaurante ("Vamos Pa' Que Coco" / RestoFlow). Backend **FastAPI + SQLite**, frontend **React (CRA) + Tailwind CSS v3**. Roles: mesero, cocinero, admin, cajero.

## Cómo correrlo

```powershell
# Terminal 1 — Backend
cd Backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload
# arranca en http://127.0.0.1:8000, crea/siembra restaurante.db solo si no existe

# Terminal 2 — Frontend
cd Frontend
npm start
# abre http://localhost:3000
```

**Usuarios demo** (contraseña `1234` para todos): `mesero1`, `cocinero1`, `admin`, `cajero1`.

Si cambias un modelo de SQLAlchemy (agregar columna a una tabla existente), **hay que borrar `Backend/restaurante.db`** y reiniciar — `init_db()` solo hace `create_all()`, no migra columnas nuevas en tablas ya creadas. Tablas *nuevas* sí se crean solas sin borrar nada.

## Qué se hizo (en orden)

### 0. Diagnóstico inicial — el proyecto no arrancaba
El repo tenía el backend y frontend prácticamente vacíos/rotos:
- `Backend/main.py` era una copia accidental de `app/routers/dashboard.py` — no había `FastAPI()`, ni CORS, ni routers registrados.
- Cada modelo SQLAlchemy tenía su propio `Base = declarative_base()` en vez de compartir uno — rompía todas las relaciones (`pedido.producto`, `cuenta.mesa`, etc.) y `init_db()` no creaba tablas reales.
- Casi todos los archivos del frontend (`services/`, `hooks/`, `components/Tablet`, `KitchenScreen`, `Dashboard`) estaban vacíos (0 bytes); solo `App.jsx` tenía una implementación inline y autosuficiente.
- `public/index.html` tenía pegado por error el código JSX de un login (en vez de HTML), lo que rompía el build.
- Windows: los `print()` con emojis (✅🌱) tumbaban uvicorn por el encoding cp1252 de la consola.

Se arregló todo lo anterior: modelos con `Base` compartida + relaciones, `main.py` real con CORS/routers/WebSocket, se construyeron desde cero todos los servicios/hooks/componentes del frontend (Tablet: mesas→cuenta→menú→carrito; Cocina con WebSocket en tiempo real; Dashboard admin), y se corrigió `index.html`.

### Fase 1 — Diseño real (Tailwind)
El usuario mostró `Ejemplos/stitch_restoflow_gesti_n_integral/`: 20 mockups HTML reales (Tailwind) + `criollo_moderno/DESIGN.md` con el sistema de diseño oficial ("Criollo Moderno": terracota `#9e3d00`, amarillo `#fed023`, Montserrat/Inter, Material Symbols).

Se instaló Tailwind v3 (⚠️ no v4, rompe con el pipeline de CRA 5) con el set completo de tokens del `DESIGN.md`, y se restilizaron las 6 pantallas que ya existían (Login, Mesas, Menú, Cocina, Cuentas por mesa, Dashboard), más:
- Nueva pantalla **CuentaDetalle** (ver pedidos ya enviados de una cuenta, marcar entregado/cancelar, pagar) — no existía antes.
- Restructura de rutas en `Tablet.jsx`: `mesa/:id` → `CuentaScreen`, `cuenta/:id` → `CuentaDetalle` (nueva), `cuenta/:id/menu` → `MenuScreen`.
- Backend: 2 endpoints nuevos (`GET /cuentas?estado=`, `PUT /cuentas/{id}`), campos de RR.HH. en `Usuario` (dni, telefono, direccion, foto_url, fecha_ingreso) + rol `cajero` agregado al enum (sin activarlo en frontend todavía, para no dejar un login sin destino).
- Layouts nuevos: `AdminLayout` (sidebar) y `TabletLayout` (topbar touch-first). Se borró `Navbar.jsx`, `COLORS`, `App.css`, `Toast.css`, `LoginScreen.module.css` por quedar sin uso.

Plan detallado de esta fase (por si sirve de referencia futura): `C:\Users\angel\.claude\plans\virtual-forging-wombat.md`

### Fase 2 — Inventario, Adicionales, foto de productos, Ficha de Empleado
Decisiones de alcance tomadas con el usuario:
- **Empleado = `Usuario` ampliado**, no hay tabla `Empleado` separada.
- **Inventario = catálogo + stock manual** — sin receta/BOM, sin descuento automático al vender.

Se construyó:
- Modelos `UnidadMedida`, `Insumo` (stock manual + alerta `stock_bajo`), `Adicional` (extras pagados de un producto, distinto del `Ingrediente` existente que es personalización gratis tipo "sin cebolla").
- `Producto.imagen_url` (ya existía en el modelo, estaba sin usar) ahora se llena vía `POST /productos/{id}/foto` (multipart, sirve en `/static/productos/...`).
- Pedidos aceptan `adicionales_ids`: el precio se suma automáticamente al `precio_unitario` snapshot.
- Frontend: pantalla **Inventario** (`InventarioView.jsx`), editor de producto extendido con foto + adicionales (`ProductoEditorModal.jsx`), **Ficha de Empleado** completa (`FichaEmpleado.jsx`, ruta `/dashboard/usuarios/:id`), y el flujo de pedido del mesero ya muestra/suma adicionales.

### Fase 3 — Caja
Decisión de alcance: **"reporte de cierre simple"** — agrega cuentas ya cerradas desde el último cierre, agrupadas por método de pago. Sin apertura de caja, sin conteo físico de efectivo, sin "descuadre".

Se construyó:
- Modelo `CierreCaja` + servicio `cierre_caja_service.py` + router `caja.py` (`GET /caja/pendiente`, `POST /caja/cerrar`, `GET /caja/historial`).
- Frontend: `CuadreCaja.jsx` (totales del día + botón "Cerrar Día"), `HistorialCaja.jsx`, `HistorialVentas.jsx` (ventas cerradas + auditoría de cancelaciones, reutiliza `/dashboard/cancelaciones` que ya existía).
- Rol **cajero** activado end-to-end: `ROLES`/`RUTAS_POR_ROL` en frontend, ruta protegida en `App.jsx` (`/dashboard/*` acepta `admin` y `cajero`), usuario demo `cajero1/1234` sembrado, sidebar de `AdminLayout` con Inventario/Caja/Historial Ventas.

### Fase 4 — Correcciones tras probarlo en el navegador + datos de prueba completos

Primera vez que el usuario lo probó en un navegador real aparecieron bugs que curl no detecta:

- **Bug de navegación**: el sidebar de `AdminLayout` usaba rutas relativas (`to="menu"`, `to="inventario"`, etc.) en los `NavLink`. Como React Router resuelve rutas relativas contra la URL actual (no contra la ruta base), cada clic se concatenaba sobre la anterior: `/dashboard/menu/menu/inventario/inventario/...`. Se arregló pasando todas a rutas absolutas (`/dashboard/menu`, etc.).
- **Dashboard reconstruido para calzar con el mockup real**: el usuario pasó el `code.html` del mockup de Dashboard. Se rehizo `ReportesView.jsx` con las 3 tarjetas KPI estilo "bento" (Ventas con % vs período anterior real, Tiempo cocina con indicador Óptimo/Alerta, Pedidos Activos desglosado cocina/mesa), gráfico de barras de Tendencia de Ventas (7 días), ranking de Productos más vendidos, y tabla de Actividad Reciente (mesas). El selector **Hoy / Últimos 7 días / Este Mes** ahora funciona de verdad — se reescribió `reporte_service.py` para calcular todo por rango de fechas en vez de tener "hoy" hardcodeado en cada función, y se agregaron 2 endpoints nuevos: `GET /dashboard/tendencia-ventas` y `GET /dashboard/actividad-reciente`.
  - Adaptación consciente: el mockup tiene columna "Mesero" en Actividad Reciente, pero el modelo de datos no registra qué mesero atiende cada mesa — se usa "Cliente" en su lugar (dato real disponible) en vez de inventar un mesero falso.
- **Datos de prueba completos** (antes la app arrancaba vacía): 17 platillos en 7 categorías (con ingredientes gratis y adicionales pagados), inventario con 24 insumos (9 a propósito con stock bajo, para ver la alerta), y actividad demo desde el primer arranque: 4 mesas ocupadas en distintos estados (Pendiente/Proceso/Entregado), 3 ventas ya cerradas, 1 cancelación. Todo vive en `producto_service.crear_menu_inicial`, `insumo_service.crear_inventario_inicial` (nuevo) y `seed_service.crear_actividad_demo` (archivo nuevo), conectado en `main.py`. Se borró `cuenta_service.crear_cuentas_demo` (versión vieja e incompleta, nunca se usaba).
- **Bug real de WebSocket**: faltaba el paquete `websockets` — sin él, uvicorn no puede aceptar conexiones WS, así que **las actualizaciones en tiempo real de Cocina nunca habían funcionado**, fallaban en silencio. Se agregó `websockets==12.0` a `requirements.txt` y se verificó con una conexión real que ahora sí llegan los eventos (`pedido_creado`, etc.) en vivo.
- **Bug real de `uvicorn --reload`**: sin el paquete `watchfiles`, uvicorn usa un watcher (`StatReload`) que vigila **todos** los archivos de la carpeta sin filtrar por extensión — incluyendo `restaurante.db`. Como la base se escribe en casi cada request, el servidor se reiniciaba solo en medio de peticiones, cortándolas (`AxiosError: Network Error` en el frontend, visible como "Uncaught runtime errors" de React en dev). Se agregó `watchfiles==0.21.0` a `requirements.txt` (con eso, el watcher por defecto solo vigila `*.py`). Verificado con 12 requests concurrentes (lecturas + escrituras) sin ningún corte.
- **Falta de manejo de errores en el frontend**: varias pantallas (`ReportesView`, `MenuScreen`, `ProductoDetail`) hacían `fetch`/`Promise.all` sin `.catch()` — cualquier error de red terminaba en la pantalla roja de errores de React en vez de un toast. Se agregó manejo de errores consistente (`.catch()` + `addToast`) en las tres.
- **Editor de producto rediseñado como página completa** (`ProductoFormPage.jsx`, rutas `/dashboard/menu/nuevo` y `/dashboard/menu/:id`), calcado del mockup de "Crear Producto e Ingredientes" — pero **sin** el concepto de receta/BOM con cantidades del mockup (eso sigue fuera de alcance, ver Inventario abajo). "Ingredientes" ahí sigue siendo tu personalización gratis existente (sin cantidad/unidad) y "Adicionales" los extras pagados. `MenuManager.jsx` quedó como lista pura; se borró `ProductoEditorModal.jsx` (reemplazado por esta página).
- **Catálogo reusable de Ingredientes/Adicionales (autocompletado)**: al deshabilitar Inventario, el usuario preguntó si eso significaba perder la posibilidad de reusar ingredientes como "bloques" en vez de reescribirlos en cada producto. Se aclaró que ese caso de uso (los checkboxes de quitar/agregar que ve el mesero al pedir) depende de `Ingrediente`/`Adicional` por producto, no de Inventario — así que se agregó un sistema liviano e independiente de sugerencia de nombres, sin tabla nueva:
  - Backend: `listar_catalogo_ingredientes`/`listar_catalogo_adicionales` en `producto_service.py` (`SELECT DISTINCT` sobre los `Ingrediente`/`Adicional` ya creados en cualquier producto). Endpoints nuevos `GET /api/ingredientes/catalogo` (lista de nombres) y `GET /api/adicionales/catalogo` (nombre + precio sugerido), ambos solo-admin.
  - Frontend: `ProductoFormPage.jsx` usa `<datalist>` nativo en los campos de nombre de Ingrediente y Adicional — al escribir sugiere nombres ya usados en otros productos, y para Adicional autocompleta el precio si el nombre coincide con uno existente.
  - Verificado con `curl` contra datos sembrados reales: `ingredientes/catalogo` devuelve 11 nombres distintos ("Sin cebolla", "Extra picante", etc.), `adicionales/catalogo` devuelve 12 pares nombre+precio.
- **Inventario deshabilitado a propósito**: el usuario decidió que Inventario es un módulo que se vende aparte, no incluido en esta entrega. Se dejó **todo el código intacto** (modelos, servicios, router, `InventarioView.jsx`) pero completamente desconectado del ciclo activo:
  - Botón del sidebar **quitado por completo** (`AdminLayout.jsx` — no está ni bloqueado ni visible, directamente no se lista en `NAV_ITEMS`).
  - Ruta `/dashboard/inventario` redirige a `/dashboard` (`Dashboard.jsx`).
  - Router `insumo.router` **comentado** en `main.py` (no registrado → `/api/insumos` da 404 y no aparece en `/docs`/OpenAPI).
  - Seed `crear_inventario_inicial(db)` comentado en `main.py` (ya no se siembra en cada arranque).
  - **Para reactivarlo el día que se venda aparte**: en `Backend/main.py` — descomentar el import de `insumo` en `app.routers`, `app.include_router(insumo.router, ...)`, y la línea `crear_inventario_inicial(db)`; en `Frontend/.../AdminLayout.jsx` volver a agregar el item de Inventario a `NAV_ITEMS`; en `Dashboard.jsx` volver a importar y rutear `InventarioView`.

## Verificado (cómo se probó)

Todo se validó por **curl contra la API real** (login, crear cuenta, crear pedido con adicional, avanzar estados, cerrar cuenta, cerrar caja, historial, subir foto y confirmar que se sirve el archivo estático), con una **conexión WebSocket real** (confirmado que los eventos en vivo llegan), con **12 requests concurrentes** para el fix del reload, y con **`npm run build` / arranque real de `uvicorn`** después de cada fase.

Esta sesión no tiene herramienta de navegador — el usuario probó a mano en Fase 4 y encontró bugs reales que curl no detecta (navegación rota, pantalla de error de red). **Conviene seguir dándole pasadas visuales**, sobre todo a lo que todavía no se probó a mano:
- El flujo Mesa → Cuenta → CuentaDetalle → Menú → Carrito (rutas reestructuradas en Fase 1).
- Inventario y el editor de fotos/adicionales de producto (Fase 2).
- Cuadre de Caja (Fase 3).
- Cocina en tiempo real con dos pestañas abiertas a la vez (para ver el WebSocket funcionando en vivo).

## Pendiente / explícitamente fuera de alcance (por ahora)

- **Devolución/reembolso** en Caja — mencionado en el mockup, no implementado.
- **Descuento automático de stock por receta** (BOM producto↔insumo) — se decidió que el stock de Inventario es 100% manual.
- **Sesiones de apertura/conteo físico de caja** con cálculo de descuadre — el cierre actual es solo agregación de lo ya cobrado por el sistema.
- El rol **cajero** reutiliza el `AdminLayout` completo (ve el sidebar entero) en vez de tener un layout propio más acotado — funciona porque el backend igual bloquea con `require_admin` los endpoints que no le corresponden, pero la UX no está pulida para ese rol específico.
- Sin pruebas automatizadas (no hay tests unitarios/integración) — todo verificado manualmente.
- `Dockerfile` de Backend y Frontend siguen vacíos (0 bytes), nunca se completaron.
- `alembic` está en `requirements.txt` pero no se usa — no hay carpeta de migraciones real, solo `Base.metadata.create_all()`. Para producción con datos reales habría que configurar migraciones de verdad.
- `Backend/app/config/database.py` tiene SQLite hardcodeado (`sqlite:///./restaurante.db`), ignorando el `DATABASE_URL` de Postgres que sí existe en `settings.py`/`.env` — es intencional para desarrollo simple, pero antes de producción real habría que decidir si se migra a Postgres.

## Archivos clave para orientarse rápido

- `Backend/main.py` — entrypoint, arma CORS, monta routers, WebSocket, static files.
- `Backend/app/models/` — un archivo por tabla, todos comparten `Base` de `app/config/database.py`.
- `Backend/app/routers/` — un archivo por recurso (auth, mesa, producto, categoria, ingrediente, adicional, insumo, pedido, cuenta, usuario, dashboard, caja).
- `Frontend/src/App.jsx` — rutas raíz por rol (`/login`, `/tablet/*`, `/kitchen`, `/dashboard/*`).
- `Frontend/src/components/Tablet/Tablet.jsx` y `Dashboard/Dashboard.jsx` — sub-rutas de cada sección.
- `Frontend/tailwind.config.js` — tokens del sistema de diseño (colores/tipografía/spacing), portados de `Ejemplos/.../criollo_moderno/DESIGN.md`.
- `Ejemplos/stitch_restoflow_gesti_n_integral/` — los 20 mockups originales + `DESIGN.md`. Referencia visual si hay que construir/ajustar algo más.

## Estado al cierre de esta sesión (2026-07-12)

Todo lo de Fase 4 (incluido el catálogo de Ingredientes/Adicionales) quedó terminado y verificado. No hay tarea a medias ni bug abierto conocido. Queda un `Backend/restaurante.db` en disco (con fecha reciente, probablemente de que lo corrieras tú mismo después de la verificación) — no se tocó, revísalo antes de asumir que está vacío o con el seed limpio si retomas.

## Si retomas y quieres seguir

Dile a Claude algo como: *"Lee CONTEXTO.md y dime en qué quedamos"* — con eso alcanza para recuperar el hilo completo. Si quieres atacar algo específico de lo pendiente, mencionalo directo (ej: "implementemos la devolución de caja" o "démosle su propio layout al cajero").
