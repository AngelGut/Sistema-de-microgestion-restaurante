from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Producto(Base):
    """
    Modelo Producto - Artículos del menú

    Ej: Hamburguesa Clásica ($8), Coca Cola ($3)
    Soft delete: activo=False en lugar de borrar
    """

    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    categoria_id = Column(
        Integer, ForeignKey("categorias.id", ondelete="RESTRICT"), nullable=False
    )
    nombre = Column(String(150), unique=True, nullable=False)
    descripcion = Column(String(500))
    precio = Column(Float, nullable=False)  # En dólares
    imagen_url = Column(String(255))
    activo = Column(Boolean, default=True)  # Soft delete

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    categoria = relationship("Categoria", back_populates="productos")
    ingredientes = relationship(
        "Ingrediente", back_populates="producto", cascade="all, delete-orphan"
    )
    adicionales = relationship(
        "Adicional", back_populates="producto", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<Producto nombre={self.nombre} precio={self.precio} activo={self.activo}>"
        )
