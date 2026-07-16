from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import StaticPool
import os

# Base para todos los modelos
Base = declarative_base()

# SQLite local (desarrollo)
DATABASE_URL = "sqlite:///./restaurante.db"

# Engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False,
)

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
