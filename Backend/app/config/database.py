from sqlalchemy import create_engine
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
    """Crea todas las tablas"""
    Base.metadata.create_all(bind=engine)
    print("✅ Base de datos inicializada")
