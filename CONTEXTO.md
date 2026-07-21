# Contexto del proyecto — Vamos Pa' Que Coco

> Documento de continuidad. Léelo primero en la próxima sesión para retomar sin perder el hilo.

## Qué es esto

Sistema de microgestión de restaurante ("Vamos Pa' Que Coco" / RestoFlow). Backend **FastAPI + SQLite**, frontend **React (CRA) + Tailwind CSS v3**. Roles: mesero, cocinero, admin, cajero.

## Cómo correrlo

### Modo desarrollo (dos consolas, hot-reload)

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

### Modo "producción local" (una sola consola, accesible desde toda la red — Fase 6)

```powershell
cd Frontend
npm run build          # solo hace falta repetir esto si cambiaste algo del frontend

cd ..\Backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --host 0.0.0.0 --port 8000
```

Con esto el backend sirve también el frontend ya compilado (`Frontend/build/`) desde el mismo proceso/puerto, y `--host 0.0.0.0` lo hace accesible desde cualquier dispositivo de la red local (tablets, celulares) entrando a `http://<IP-de-la-laptop>:8000`. Ver Fase 6 para el detalle de por qué y el firewall.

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

### Fase 5 — Admin gestiona mesas, cobro con calculadora, correcciones de fondo y auditoría pre-despliegue

- **Admin puede entrar a Mesas y tomar pedidos** (antes solo el mesero). Se descubrió que reusar la ruta `/tablet` para admin causaba un remount completo de todo el layout (sidebar/scroll saltando, Dashboard recargando lento) — la solución correcta no fue compartir la ruta, sino **compartir el componente en dos instancias separadas**: nuevo `MesasRoutes.jsx` (el árbol mesa→cuenta→menú→pago) se monta tanto en `/tablet/*` (mesero, dentro de `TabletLayout`) como en `/dashboard/mesas/*` (admin, dentro de `AdminLayout`, sin salir nunca de ese árbol). Nuevo hook `useMesasBasePath()` resuelve la base correcta en cada instancia para que la navegación interna no quede hardcodeada a `/tablet/...`. `AdminLayout` detecta la ruta `mesas` y le da el mismo contenedor de altura fija/scroll interno que usa Tablet (si no, se veía roto).
- **Sidebars colapsables** (Admin y Tablet): botón para contraer a solo íconos, con estado persistido en `localStorage` (hook `useSidebarCollapsed`). Componente compartido `SidebarNavItem.jsx`.
- **Flecha de "volver" unificada**: antes cada pantalla dibujaba su propia flecha en su header (duplicado, inconsistente). Ahora cada layout (`AdminLayout`/`TabletLayout`) pone **una sola flecha fija arriba-izquierda** que hace `navigate(-1)`, siempre en el mismo lugar.
- **Pantalla de Pago real** (`PagoScreen.jsx`, ruta `.../cuenta/:id/pagar`): antes "Pagar Cuenta" cerraba la cuenta directo en efectivo sin preguntar nada. Ahora abre una pantalla con selector de método (Efectivo/Tarjeta/Transferencia), campo de propina, y para efectivo una calculadora de cambio con montos sugeridos.
- **Ingredientes en rojo, adicionales en verde**: en Cocina, la Cuenta del mesero y el Carrito, los ingredientes gratis quitados salen en rojo (`− Sin cebolla`) y los adicionales pagados en verde (`+ Extra queso (+$2.00)`). De paso se corrigió un bug real: el backend guarda los adicionales dentro del mismo JSON de `especificaciones` bajo la clave especial `"_adicionales"`, y como nada lo filtraba, esa clave se mostraba literalmente como si fuera un ingrediente más. Nuevo helper `separarEspecificaciones()` en `formatters.js`.
- **Bug de zona horaria corregido**: el backend guarda fechas con `datetime.utcnow()` (sin sufijo `Z`), y el navegador las interpretaba como hora LOCAL en vez de UTC — desfase de ~4h en Venezuela, causaba que el timer de cocina mostrara minutos negativos/gigantes. Se agregó `parseFechaUTC()` en `formatters.js` (agrega `Z` si el string no trae zona) y se usa en `formatHora`/`formatFechaHora`/`minutosDesde`.
- **Timer de cocina real**: `TimerDisplay.jsx` ya tenía la lógica de "urgente a los 15 min" pero mostraba la hora fija de creación en vez de contar. Ahora muestra minutos transcurridos en vivo, actualizándose solo.
- **Menú e Historial de Ventas con filtros**: `MenuManager.jsx` ganó búsqueda por nombre, filtro por categoría y un botón de estado que cicla Todos→Activos→Inactivos. `HistorialVentas.jsx` ganó búsqueda por cliente, filtro por mesa, método de pago y rango de fechas. `HistorialCaja.jsx` tiene un botón "Ver detalle" por cierre que lleva a Historial de Ventas con el rango exacto de ese cierre ya aplicado (reconstruido a partir de los timestamps del cierre anterior y el actual, porque no se guarda la lista de cuentas por cierre).
- **Reactivar producto**: existía "Desactivar" pero no había forma de volver a activar un producto desde la UI. Nuevo endpoint `POST /productos/{id}/activar` + botón "Activar" en Menú. Nuevo `GET /productos/todos` (admin) para que el panel vea también los inactivos (el público `GET /productos` sigue mostrando solo activos).
- **Propinas contabilizadas en Caja**: antes los totales por método de pago (Efectivo/Tarjeta/Transferencia) en Caja no incluían la propina, así que no coincidían con lo que realmente entraba por cada canal ni servían para saber cuánto darle al mesero. `CierreCaja` tiene columna nueva `total_propinas`; cada total por método ahora suma cuenta+propina, y se reporta la propina aparte (tarjeta destacada en `CuadreCaja.jsx`, columna en `HistorialCaja.jsx`).
- **Editar pedido ya enviado a cocina**: nuevo botón "Editar" en la Cuenta del mesero (solo mientras el pedido no esté entregado/cancelado) que reabre el mismo selector de ingredientes/adicionales, precargado, para corregir errores de toma de pedido. `Pedido` tiene columna nueva `editado_en`; el ticket de Cocina muestra un banner ámbar pulsante "PEDIDO EDITADO — revisar cambios" cuando corresponde. Nuevo endpoint `PUT /pedidos/{id}/editar` + evento WebSocket `pedido_editado`.
- **Panéo completo pre-despliegue**: se probó el ciclo end-to-end real (login 4 roles → mesa → cuenta → pedido → cocina → cobro → caja → historial → dashboard) y se encontraron y corrigieron 3 bugs reales que no eran visibles a simple vista:
  - `obtener_producto()` filtraba solo activos, así que "Editar" sobre un producto desactivado daba 404. Corregido — ahora esa función busca activos e inactivos (el listado público filtra por su cuenta en otro lado).
  - **Las cuentas abiertas mostraban $0.00 de total** en el panel "Cuentas Activas" y en la pantalla de una mesa específica. `Cuenta.total` (columna en BD) solo se recalcula al cerrar la cuenta; mientras está abierta se queda en 0. Se corrigió en 3 endpoints (`GET /cuentas`, `GET /mesas/{id}`, `GET /mesas/{id}/cuentas`) para calcular el total al vuelo con `calcular_total_cuenta()` en vez de leer la columna stale.
  - Quedan sin usar (código muerto, no rompen nada, no se tocaron): `obtener_pedidos_cancelados()` y `obtener_tiempo_promedio_cocina()` en `pedido_service.py` (stubs `pass`, reemplazados hace tiempo por las versiones `_periodo` en `reporte_service.py`).
- Hay una funcionalidad de impresora térmica ya construida (`printer_service.py`, ~320 líneas) conectada a creación/cancelación de pedido y cierre de cuenta, pero **apagada por defecto** (`PRINTER_ENABLED=False` en `.env`) — genera el texto del ticket pero no envía nada a un puerto real (`# TODO: enviar a puerto serie/USB`). No es un bug, es una funcionalidad dormida a futuro.

**Cambios de esquema esta fase** (dos columnas nuevas, requirió borrar `restaurante.db`): `CierreCaja.total_propinas`, `Pedido.editado_en`.

### Fase 6 — Despliegue: laptop-servidor en red local, camino hacia un `.exe`

El usuario planteó cómo desplegar esto en el restaurante real. Se conversó (sin implementar todavía) la decisión de fondo: **laptop local como servidor**, no nube (VPS/Vercel), por tres razones técnicas propias de este stack:
1. SQLite (un archivo) no funciona en plataformas serverless como Vercel (filesystem efímero).
2. El WebSocket de Cocina en tiempo real tampoco encaja bien en funciones serverless.
3. La impresora térmica (`printer_service.py`, hoy dormida) necesita conexión USB/serial directa a una máquina física — imposible desde la nube.

Además, un VPS deja al restaurante sin sistema si se cae el internet del local; la laptop local sigue funcionando aunque no haya internet. Requisitos mínimos de esa laptop que se le compartieron al usuario (nada de esto se implementó, es referencia para cuando compre/dedique el equipo): dual-core modesto + 4-8GB RAM ya alcanza, pero **SSD es importante** (SQLite escribe en cada pedido), enchufada permanentemente (no a batería), idealmente con UPS, conectada por cable Ethernet al router, y configurada para que nunca entre en suspensión.

Plan de empaquetado acordado en dos pasos:
1. **Ahora**: acceso por navegador desde cualquier dispositivo de la red local (esto es lo que se implementó hoy, ver abajo).
2. **Meta siguiente**: empaquetar como un **`.exe` compilado** (con PyInstaller o similar) envuelto en una ventana nativa tipo app de escritorio en vez de "consola + navegador" — el usuario pidió apuntar hacia ahí explícitamente. Sigue pendiente de implementar.

**Lo que sí se implementó hoy** — fusionar backend y frontend en un solo proceso (paso necesario tanto para simplificar el acceso en red como para el futuro `.exe`, que necesita ser un único ejecutable):
- `Backend/main.py`: si existe `Frontend/build/` (generado con `npm run build`), el backend ahora también sirve el frontend compilado — monta `Frontend/build/static` en `/static`, y una ruta catch-all `GET /{full_path:path}` registrada al final devuelve el archivo real si existe (`favicon.ico`, etc.) o cae a `index.html` para que React Router resuelva las rutas del lado del cliente (`/tablet`, `/dashboard/menu`, etc). Si no existe el build, la API sigue funcionando sola (modo desarrollo normal).
- **Colisión de rutas resuelta**: el backend ya usaba `/static` para servir fotos de producto subidas — pero el build de React también necesita `/static` para sus propios JS/CSS. Se renombró el mount de fotos de `/static` a **`/media`** (`producto.py`: `imagen_url` ahora arma `/media/productos/...`) para dejarle `/static` libre al build de React, que es donde React lo espera por convención.
- **Bug crítico corregido — URLs de API/WebSocket hardcodeadas a `localhost`**: `Frontend/src/services/api.js` y `services/websocket.js` apuntaban fijo a `http://localhost:8000` / `ws://localhost:8000/ws`. Eso funciona en la misma laptop, pero **"localhost" en un celular apunta al propio celular**, no a la laptop — el acceso desde otro dispositivo de la red nunca hubiera funcionado sin esto. Se cambió `api.js` a usar la ruta relativa `/api` por defecto, y `websocket.js` a derivar el host dinámicamente de `window.location.host`. Con esto cualquier dispositivo que abra `http://<IP-laptop>:8000` habla automáticamente con el backend correcto, sin configurar nada por dispositivo (`REACT_APP_API_URL`/`REACT_APP_WS_URL` siguen disponibles si algún día hace falta separar backend/frontend en dev).
- **Acceso desde la red**: IP de la laptop en su WiFi identificada (`10.0.0.106` al momento de escribir esto — puede cambiar). Se intentó crear una regla de firewall de Windows (`New-NetFirewallRule`, puerto 8000, perfil Privado) pero **la sesión no tenía permisos de administrador** y la elevación (`Start-Process -Verb RunAs`) no se pudo aprobar de forma no interactiva. Comando para que el usuario lo corra él mismo en una PowerShell como administrador si el firewall bloquea la conexión desde otros dispositivos:
  ```powershell
  New-NetFirewallRule -DisplayName "Vamos Pa Que Coco (LAN)" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow -Profile Private
  ```
- Verificado por curl (local y contra la IP de red) que sirve el `index.html`, las rutas SPA caen bien a `index.html`, los assets JS/CSS cargan, y el login sigue funcionando — pero **no se verificó todavía desde un dispositivo físico real** (tablet/celular) porque eso lo está haciendo el usuario ahora mismo, en paralelo.

**Estado al momento de escribir esto**: recién arrancó la etapa de "conectar y probar" desde dispositivos reales en la red local. Todavía no se sabe si el firewall dejó pasar la conexión sin la regla manual. El siguiente hito después de validar esto es empezar el empaquetado como `.exe`.

## Verificado (cómo se probó)

Todo se validó por **curl contra la API real** (login, crear cuenta, crear pedido con adicional, avanzar estados, cerrar cuenta, cerrar caja, historial, subir foto y confirmar que se sirve el archivo estático), con una **conexión WebSocket real** (confirmado que los eventos en vivo llegan), con **12 requests concurrentes** para el fix del reload, y con **`npm run build` / arranque real de `uvicorn`** después de cada fase.

Esta sesión no tiene herramienta de navegador — el usuario probó a mano y encontró bugs reales que curl no detecta (Fase 4: navegación rota, pantalla de error de red). **Conviene seguir dándole pasadas visuales**, sobre todo a lo que todavía no se probó a mano:
- El flujo Mesa → Cuenta → CuentaDetalle → Menú → Carrito → Pago (rutas reestructuradas en Fase 1 y 5).
- Inventario y el editor de fotos/adicionales de producto (Fase 2) — Inventario sigue deshabilitado a propósito.
- Cuadre de Caja con propinas (Fase 3 y 5).
- Cocina en tiempo real con dos pestañas abiertas a la vez, incluyendo el banner de "pedido editado" (Fase 5).
- Admin gestionando mesas desde `/dashboard/mesas` (Fase 5) — probado por API, no visualmente en un navegador real.

En Fase 5 se agregó una técnica de verificación nueva: para probar cambios de backend sin interrumpir el servidor que el usuario tenía corriendo, se levantaba una **instancia aislada en el puerto 8001** apuntando a una base de datos temporal (usando `--app-dir` de uvicorn con un `cwd` distinto, ya que `DATABASE_URL` es relativa al directorio de trabajo). Útil para seguir probando cambios de esquema sin arriesgar los datos del usuario ni sus consolas abiertas.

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

## Estado actual (última actualización: 2026-07-18)

Fase 5 quedó terminada y verificada — incluidos los 3 bugs reales encontrados en el panéo pre-despliegue. **Fase 6 (despliegue) está en curso, a medias**: se implementó el modo "producción local" (backend sirviendo el frontend compilado, accesible por red vía `--host 0.0.0.0`) y se dejó el servidor corriendo para que el usuario probara desde su tablet y su celular por WiFi. Todavía no hay confirmación de si esa prueba funcionó — en particular, el firewall de Windows puede estar bloqueando la conexión (no se pudo crear la regla automáticamente por falta de permisos de administrador en esta sesión; el comando manual para el usuario está en la sección de Fase 6).

**Siguiente hito explícito que pidió el usuario**: una vez validado el acceso por red, empezar el empaquetado como **`.exe` compilado** con ventana nativa (no implementado todavía — ver plan en Fase 6).

`Backend/restaurante.db` fue borrado y regenerado durante esta sesión (columnas nuevas de Fase 5: `CierreCaja.total_propinas`, `Pedido.editado_en`) — sigue con el seed limpio estándar (17 productos, 7 categorías, 4 usuarios demo), no se le agregó nada manual desde entonces.

## Si retomas y quieres seguir

Dile a Claude algo como: *"Lee CONTEXTO.md y dime en qué quedamos"* — con eso alcanza para recuperar el hilo completo. Si la prueba desde la tablet/celular ya funcionó (o si sigue fallando), dilo directo para retomar ahí. Si quieres atacar algo específico de lo pendiente, mencionalo directo (ej: "empecemos con el `.exe`", "implementemos la devolución de caja", "démosle su propio layout al cajero").
