# Base de datos

RestoFlow usa una base de datos relacional administrada con SQLAlchemy. En Docker Compose se usa PostgreSQL 16; en desarrollo local, SQLite como alternativa ([ADR 0005](../adr/0005-base-datos-por-entorno.md)). El esquema se versiona con Alembic; los cambios se aplican mediante migraciones, descritas en la [guía de migraciones](../instalacion/migraciones.md).

Esta descripción corresponde a la versión de esquema `002`.

## Diagrama entidad-relación

```mermaid
erDiagram
    CATEGORIAS ||--o{ PRODUCTOS : "agrupa"
    PRODUCTOS ||--o{ INGREDIENTES : "personaliza"
    PRODUCTOS ||--o{ ADICIONALES : "ofrece"
    PRODUCTOS ||--o{ PEDIDOS : "se pide en"
    MESAS |o--o{ CUENTAS : "atiende"
    CUENTAS ||--o{ PEDIDOS : "contiene"
    USUARIOS |o--o{ PEDIDOS : "cancela"
    USUARIOS |o--o{ CIERRES_CAJA : "registra"
    UNIDADES_MEDIDA ||--o{ INSUMOS : "mide"

    CATEGORIAS {
        int id PK
        string nombre UK
        int orden
        boolean activo
    }
    PRODUCTOS {
        int id PK
        int categoria_id FK
        string nombre UK
        float precio
        boolean activo
    }
    INGREDIENTES {
        int id PK
        int producto_id FK
        string nombre
    }
    ADICIONALES {
        int id PK
        int producto_id FK
        string nombre
        float precio_extra
    }
    MESAS {
        int id PK
        int numero UK
        int capacidad
        string estado
    }
    CUENTAS {
        int id PK
        int mesa_id FK
        int numero_secuencial
        string nombre_cliente
        string estado
        float total
        string metodo_pago
    }
    PEDIDOS {
        int id PK
        int cuenta_id FK
        int producto_id FK
        int cancelado_por_usuario_id FK
        int cantidad
        float precio_unitario
        string estado
        json especificaciones
    }
    USUARIOS {
        int id PK
        string username UK
        string rol
        boolean activo
    }
    CIERRES_CAJA {
        int id PK
        int cajero_usuario_id FK
        float total_recaudado
        int cuentas_incluidas
    }
    UNIDADES_MEDIDA {
        int id PK
        string nombre UK
        string abreviatura
    }
    INSUMOS {
        int id PK
        int unidad_medida_id FK
        string nombre
        float stock_actual
        float stock_minimo
    }
```

El diagrama muestra las columnas principales de cada tabla; el detalle completo está en el diccionario de datos.

## Relaciones

| Relación | Cardinalidad | Al eliminar el registro principal |
| --- | --- | --- |
| `categorias` → `productos` | Una categoría tiene muchos productos. | Se impide (`RESTRICT`) si la categoría tiene productos. |
| `productos` → `ingredientes` | Un producto tiene muchas opciones de personalización. | Se eliminan sus ingredientes (`CASCADE`). |
| `productos` → `adicionales` | Un producto tiene muchos extras con costo. | Se eliminan sus adicionales (`CASCADE`). |
| `productos` → `pedidos` | Un producto aparece en muchos pedidos. | Se impide (`RESTRICT`) si el producto tiene pedidos. |
| `mesas` → `cuentas` | Una mesa tiene varias cuentas, incluso al mismo tiempo; una cuenta puede no tener mesa. | La cuenta conserva su historial sin mesa (`SET NULL`). |
| `cuentas` → `pedidos` | Una cuenta contiene muchos pedidos. | Se eliminan sus pedidos (`CASCADE`). |
| `usuarios` → `pedidos` | Un usuario puede cancelar muchos pedidos. | El pedido conserva la cancelación sin usuario (`SET NULL`). |
| `usuarios` → `cierres_caja` | Un usuario registra muchos cierres de caja. | El cierre se conserva sin usuario (`SET NULL`). |
| `unidades_medida` → `insumos` | Una unidad de medida se usa en muchos insumos. | Se impide (`RESTRICT`) si la unidad está en uso. |

Los productos y las categorías se desactivan con el campo `activo` en lugar de eliminarse, para conservar el historial de ventas. Los usuarios y los insumos tampoco se eliminan desde la aplicación: se marcan como inactivos. Los ingredientes y adicionales de un producto sí se eliminan.

## Diccionario de datos

En las tablas, **Nulo** indica si la columna admite valores vacíos. Las columnas `created_at` y `updated_at` registran la fecha de creación y de última modificación; la aplicación las asigna automáticamente en UTC.

### `usuarios`

Empleados que usan el sistema. Incluye sus datos de recursos humanos ([ADR 0007](../adr/0007-empleado-como-usuario.md)).

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `nombre` | Texto (100) | No | | Nombre completo. |
| `username` | Texto (50) | No | Única | Nombre de usuario para iniciar sesión. |
| `password_hash` | Texto (255) | No | | Contraseña cifrada con bcrypt; nunca se guarda en texto plano. |
| `rol` | Texto (20) | No | | `admin`, `mesero`, `cocinero` o `cajero` ([ADR 0003](../adr/0003-acceso-por-roles.md)). |
| `activo` | Booleano | Sí | | Si puede iniciar sesión. Por defecto, verdadero. |
| `dni` | Texto (20) | Sí | | Documento de identidad. |
| `telefono` | Texto (20) | Sí | | Teléfono de contacto. |
| `direccion` | Texto (255) | Sí | | Dirección. |
| `foto_url` | Texto (500) | Sí | | Ruta de la foto del empleado. |
| `fecha_ingreso` | Fecha y hora | Sí | | Fecha de ingreso al restaurante. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `mesas`

Mesas físicas del restaurante.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `numero` | Entero | No | Única | Número visible de la mesa. |
| `capacidad` | Entero | No | | Cantidad de personas. |
| `estado` | Texto (20) | No | | `disponible`, `ocupada` o `mantenimiento`. Por defecto, `disponible`. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `cuentas`

Agrupa los pedidos de un cliente. Una mesa puede tener varias cuentas abiertas a la vez.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `mesa_id` | Entero | Sí | FK → `mesas.id` | Mesa de la cuenta. Vacío si la cuenta no tiene mesa asignada. |
| `numero_secuencial` | Entero | No | | Número consecutivo para el recibo. |
| `nombre_cliente` | Texto (100) | No | | Nombre del cliente que ordena. |
| `estado` | Texto (20) | No | | `abierta`, `pagando` o `cerrada`. Por defecto, `abierta`. |
| `total` | Decimal | Sí | | Total de la cuenta, calculado a partir de sus pedidos. |
| `metodo_pago` | Texto (50) | Sí | | Método de pago al cerrar: `efectivo`, `tarjeta`, `transferencia` u otro. |
| `propina` | Decimal | Sí | | Propina registrada al cobrar. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |
| `closed_at` | Fecha y hora | Sí | | Momento del cierre de la cuenta. |

### `pedidos`

Cada producto pedido dentro de una cuenta.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `cuenta_id` | Entero | No | FK → `cuentas.id` | Cuenta a la que pertenece. |
| `producto_id` | Entero | No | FK → `productos.id` | Producto pedido. |
| `cantidad` | Entero | No | | Unidades pedidas; debe ser mayor que cero. |
| `especificaciones` | JSON | Sí | | Personalización del cliente. La clave `_adicionales` lista los extras elegidos con su precio. |
| `precio_unitario` | Decimal | No | | Precio del producto más sus adicionales al momento de pedir. No cambia si luego se modifica el precio del producto. |
| `estado` | Texto (20) | No | | `espera`, `en_proceso`, `entregado`, `devuelto` o `cancelado`. Por defecto, `espera`. |
| `cancelado_por_motivo` | Texto (255) | Sí | | Motivo de la cancelación. |
| `cancelado_por_usuario_id` | Entero | Sí | FK → `usuarios.id` | Usuario que canceló el pedido. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |
| `delivered_at` | Fecha y hora | Sí | | Momento de la entrega en la mesa. |
| `editado_en` | Fecha y hora | Sí | | Última corrección del pedido después de crearlo. |

### `categorias`

Secciones del menú, como bebidas o postres.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `nombre` | Texto (100) | No | Única | Nombre de la categoría. |
| `orden` | Entero | Sí | | Posición en el menú. Por defecto, `0`. |
| `activo` | Booleano | No | | Si se muestra en el menú. Por defecto, verdadero. Agregada en la migración `002`. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `productos`

Artículos del menú.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `categoria_id` | Entero | No | FK → `categorias.id` | Categoría del producto. |
| `nombre` | Texto (150) | No | Única | Nombre del producto. |
| `descripcion` | Texto (500) | Sí | | Descripción para el menú. |
| `precio` | Decimal | No | | Precio actual. |
| `imagen_url` | Texto (255) | Sí | | Ruta de la imagen del producto. |
| `activo` | Booleano | Sí | | Si está disponible para pedir. Por defecto, verdadero. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `ingredientes`

Opciones de personalización sin costo, como "sin cebolla".

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `producto_id` | Entero | No | FK → `productos.id` | Producto al que aplica. |
| `nombre` | Texto (100) | No | | Texto de la opción. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `adicionales`

Extras con costo que el cliente puede agregar a un producto ([ADR 0006](../adr/0006-inventario-adicional.md)).

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `producto_id` | Entero | No | FK → `productos.id` | Producto al que aplica. |
| `nombre` | Texto (100) | No | | Nombre del extra. |
| `precio_extra` | Decimal | No | | Monto que se suma al precio del producto. |
| `activo` | Booleano | Sí | | Si está disponible. Por defecto, verdadero. |

### `unidades_medida`

Catálogo de unidades para el inventario, como kilogramos o litros.

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `nombre` | Texto (50) | No | Única | Nombre de la unidad. |
| `abreviatura` | Texto (10) | No | | Abreviatura, como `kg` o `ml`. |

### `insumos`

Inventario de insumos. El stock se ajusta manualmente; las ventas no lo descuentan ([ADR 0006](../adr/0006-inventario-adicional.md)).

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `nombre` | Texto (100) | No | | Nombre del insumo. |
| `tipo_insumo` | Texto (50) | Sí | | Clasificación, como proteína o lácteo. |
| `unidad_medida_id` | Entero | No | FK → `unidades_medida.id` | Unidad en que se mide. |
| `stock_actual` | Decimal | No | | Cantidad disponible. Por defecto, `0`. |
| `stock_minimo` | Decimal | No | | Cantidad mínima antes de reponer. Por defecto, `0`. |
| `activo` | Booleano | Sí | | Si está en uso. Por defecto, verdadero. |
| `created_at`, `updated_at` | Fecha y hora | Sí | | Auditoría. |

### `cierres_caja`

Resumen de cada cierre de caja: totales de las cuentas cerradas desde el cierre anterior ([ADR 0008](../adr/0008-cierre-caja-simple.md)).

| Columna | Tipo | Nulo | Clave | Descripción |
| --- | --- | --- | --- | --- |
| `id` | Entero | No | PK | Identificador. |
| `cajero_usuario_id` | Entero | Sí | FK → `usuarios.id` | Usuario que realizó el cierre. |
| `total_efectivo` | Decimal | No | | Total cobrado en efectivo. |
| `total_tarjeta` | Decimal | No | | Total cobrado con tarjeta. |
| `total_transferencia` | Decimal | No | | Total cobrado por transferencia. |
| `total_otros` | Decimal | No | | Total de otros métodos de pago. |
| `total_recaudado` | Decimal | No | | Suma de todos los métodos. |
| `total_propinas` | Decimal | No | | Total de propinas. |
| `cuentas_incluidas` | Entero | No | | Cantidad de cuentas incluidas en el cierre. |
| `created_at` | Fecha y hora | Sí | | Momento del cierre. |

### `alembic_version`

Tabla técnica de Alembic. Guarda la versión de esquema aplicada (`version_num`); no debe modificarse manualmente.
