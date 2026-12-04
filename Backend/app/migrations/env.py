"""Entorno de Alembic para RestoFlow (RFC 0002).

Conecta Alembic con el proyecto:
- Usa la misma URL de base de datos que la aplicación (variable DATABASE_URL,
  o SQLite local como alternativa), definida en app/config/database.py.
- Carga todos los modelos para que Alembic conozca el esquema esperado.
"""
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config.database import Base, DATABASE_URL
import app.models  # noqa: F401  (registra todas las tablas en Base.metadata)

config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL.replace("%", "%%"))

# Al ejecutar "alembic" desde la terminal se usa la configuración de logs de
# alembic.ini. Cuando la propia aplicación aplica las migraciones al arrancar,
# se respeta la configuración de logs del servidor.
if config.config_file_name is not None and not config.attributes.get(
    "desde_aplicacion"
):
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Genera el SQL sin conectarse a la base (alembic upgrade head --sql)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Aplica las migraciones conectándose a la base."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # SQLite no permite ALTER TABLE completo; el modo "batch" recrea la
            # tabla cuando hace falta. En PostgreSQL no cambia nada.
            render_as_batch=connection.dialect.name == "sqlite",
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
