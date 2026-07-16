from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Ingrediente(Base):
    """
    Modelo Ingrediente - Ingredientes para especificaciones

    Ej: Sin cebolla, Sin tomate, Extra picante, etc.
    Vinculado a productos (una hamburguesa puede tener múltiples ingredientes)
    """

    __tablename__ = "ingredientes"

    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(
        Integer, ForeignKey("productos.id", ondelete="CASCADE"), nullable=False
    )
    nombre = Column(String(100), nullable=False)  # Sin cebolla, sin tomate, etc

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    producto = relationship("Producto", back_populates="ingredientes")

    def __repr__(self):
        return f"<Ingrediente nombre={self.nombre} producto_id={self.producto_id}>"
