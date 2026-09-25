from sqlalchemy import create_engine, inspect, text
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


def init_db():
    """Crea las tablas y aplica ajustes simples al esquema existente."""
    Base.metadata.create_all(bind=engine)

    # create_all no añade columnas a una tabla que ya existe. Esta mejora es
    # necesaria para instalaciones ya creadas antes de poder ocultar categorías
    # del menú sin eliminar su historial.
    columnas_categoria = {
        columna["name"] for columna in inspect(engine).get_columns("categorias")
    }
    if "activo" not in columnas_categoria:
        with engine.begin() as conexion:
            conexion.execute(
                text("ALTER TABLE categorias ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE")
            )
    print("✅ Base de datos inicializada")
