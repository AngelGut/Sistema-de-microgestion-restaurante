from pathlib import Path

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import StaticPool
import os

# Base para todos los modelos
Base = declarative_base()

# Railway inyecta DATABASE_URL para PostgreSQL. SQLite queda como fallback
# para desarrollo local cuando no se define ninguna variable.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./restaurante.db")

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine_options = {"echo": False}
if DATABASE_URL.startswith("sqlite"):
    engine_options.update(
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

engine = create_engine(DATABASE_URL, **engine_options)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency para FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _config_alembic():
    """Configuración de Alembic con rutas absolutas, válida sin importar
    desde qué carpeta se arranque la aplicación."""
    from alembic.config import Config

    carpeta_backend = Path(__file__).resolve().parents[2]
    config = Config(str(carpeta_backend / "alembic.ini"))
    config.set_main_option(
        "script_location", str(carpeta_backend / "app" / "migrations")
    )
    # Evita que Alembic reemplace la configuración de logs del servidor.
    config.attributes["desde_aplicacion"] = True
    return config


def init_db():
    """Aplica las migraciones pendientes de la base de datos (RFC 0002).

    El esquema se versiona con Alembic (app/migrations). Una base creada
    antes de adoptar Alembic se marca con la versión que ya tiene, sin
    recrear sus tablas ni tocar sus datos, y luego recibe solo lo que falte.
    """
    from alembic import command

    config = _config_alembic()
    inspector = inspect(engine)
    tablas = set(inspector.get_table_names())

    if "alembic_version" not in tablas and "categorias" in tablas:
        columnas_categoria = {
            columna["name"] for columna in inspector.get_columns("categorias")
        }
        version_actual = "002" if "activo" in columnas_categoria else "001"
        command.stamp(config, version_actual)

    command.upgrade(config, "head")
    print("✅ Base de datos inicializada")
