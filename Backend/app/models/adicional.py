from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class Adicional(Base):
    """
    Modelo Adicional - Extras pagados de un producto (ej: "Extra queso +$2.50").

    Distinto de Ingrediente (personalización gratis/removible). El cliente
    puede elegir varios adicionales al pedir; cada uno suma su precio al pedido.
    """

    __tablename__ = "adicionales"

    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(
        Integer, ForeignKey("productos.id", ondelete="CASCADE"), nullable=False
    )
    nombre = Column(String(100), nullable=False)
    precio_extra = Column(Float, nullable=False)
    activo = Column(Boolean, default=True)

    producto = relationship("Producto", back_populates="adicionales")

    def __repr__(self):
        return f"<Adicional nombre={self.nombre} precio_extra={self.precio_extra}>"
