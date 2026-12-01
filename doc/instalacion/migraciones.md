# Migraciones de base de datos

El esquema de la base de datos se versiona con [Alembic](https://alembic.sqlalchemy.org/), según el [RFC 0002](../RFC/0002-migraciones-base-datos.md). Cada cambio de tablas o columnas se registra en una migración: un archivo con una función `upgrade()` que aplica el cambio y otra `downgrade()` que lo revierte.

## Ubicación

| Ruta | Contenido |
| --- | --- |
| `Backend/alembic.ini` | Configuración general de Alembic. No contiene credenciales. |
| `Backend/app/migrations/env.py` | Conexión con el proyecto: usa `DATABASE_URL` (o SQLite local si no está definida) y los modelos de `app/models`. |
| `Backend/app/migrations/versions/` | Migraciones en orden. |

| Versión | Cambio |
| --- | --- |
| `001` | Esquema inicial: tablas existentes antes de adoptar Alembic. |
| `002` | Agrega `categorias.activo` para ocultar categorías sin borrar su historial. |

Alembic registra en la tabla `alembic_version` la versión aplicada a cada base.

## Aplicación automática

Al iniciar, el backend ejecuta `init_db()`, que aplica las migraciones pendientes. Esto ocurre igual con `uvicorn` local y en el contenedor de Docker, por lo que no hace falta ejecutar comandos adicionales para arrancar la aplicación.

Si encuentra una base creada antes de adoptar Alembic (sin la tabla `alembic_version`), la marca con la versión que corresponde a su esquema y aplica solo lo que falte. No recrea tablas ni elimina datos.

## Comandos manuales

Se ejecutan desde `Backend`, con el entorno virtual activo. Sin `DATABASE_URL`, actúan sobre la base SQLite local `restaurante.db`.

| Comando | Uso |
| --- | --- |
| `alembic current` | Muestra la versión aplicada. |
| `alembic history` | Muestra la cadena de migraciones. |
| `alembic upgrade head` | Aplica las migraciones pendientes. |
| `alembic downgrade -1` | Revierte la última migración. |
| `alembic check` | Indica si los modelos tienen cambios sin migración. |

En Docker, los mismos comandos se ejecutan dentro del contenedor del backend:

```powershell
docker compose exec backend alembic current
```

## Crear una migración

1. Actualiza la rama desde la rama de integración para partir de la última migración.
2. Modifica o crea el modelo en `Backend/app/models/` y, si es nuevo, regístralo en `app/models/__init__.py`.
3. Genera el borrador:

   ```powershell
   alembic revision --autogenerate -m "descripcion del cambio"
   ```

4. Revisa el archivo generado en `versions/`: la detección automática puede omitir o interpretar mal algunos cambios. Para columnas obligatorias en tablas con datos, define un valor por defecto (`server_default`).
5. Prueba `alembic upgrade head`, `alembic downgrade -1` y de nuevo `alembic upgrade head`, y ejecuta `pytest`.
6. Incluye el modelo y la migración en el mismo commit.

Si dos ramas crean migraciones desde la misma versión, Alembic detectará dos versiones finales (`multiple heads`). Coordina los cambios de esquema con el equipo; si ocurre, se resuelve con `alembic merge heads`.

## Respaldo y recuperación

Antes de aplicar migraciones a una base con datos reales, crea un respaldo.

**SQLite (desarrollo local):** con el backend detenido, copia el archivo `Backend/restaurante.db`.

**PostgreSQL (Docker Compose):** usa el usuario y la base definidos en tu `.env` (por defecto `restaurante` y `restaurante_db`).

```powershell
# Crear respaldo
docker compose exec postgres pg_dump -U restaurante -d restaurante_db --clean --if-exists -f /tmp/respaldo.sql
docker compose cp postgres:/tmp/respaldo.sql ./respaldo.sql

# Restaurar
docker compose cp ./respaldo.sql postgres:/tmp/respaldo.sql
docker compose exec postgres psql -U restaurante -d restaurante_db -f /tmp/respaldo.sql
```

El respaldo incluye la tabla `alembic_version`, por lo que la base restaurada conserva su versión de esquema. No subas archivos de respaldo al repositorio.
