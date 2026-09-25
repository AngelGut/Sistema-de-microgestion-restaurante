from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Categoria(Base):
    """
    Modelo Categoria - Categorías de menú

    Ejemplos: Hamburguesas, Tacos, Bebidas, Postres
    """

    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False)
    orden = Column(Integer, default=0)  # Para ordenar en UI
    # Se conserva en la base para no romper productos ni ventas históricas,
    # pero deja de aparecer en el menú del mesero.
    activo = Column(Boolean, default=True, nullable=False)

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    productos = relationship("Producto", back_populates="categoria")

    def __repr__(self):
        return f"<Categoria nombre={self.nombre}>"
