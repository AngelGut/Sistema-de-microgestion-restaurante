from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Insumo(Base):
    """
    Modelo Insumo - Catálogo de inventario (ingredientes/insumos con stock).

    Independiente del modelo Ingrediente (que es la opción de personalización
    del cliente, ej: "Sin cebolla"). Insumo es para control de stock del admin,
    sin descuento automático al vender (stock se ajusta manualmente).
    """

    __tablename__ = "insumos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    tipo_insumo = Column(String(50), nullable=True)  # Proteína, Lácteo, Vegetal, etc.
    unidad_medida_id = Column(
        Integer, ForeignKey("unidades_medida.id", ondelete="RESTRICT"), nullable=False
    )
    stock_actual = Column(Float, default=0.0, nullable=False)
    stock_minimo = Column(Float, default=0.0, nullable=False)
    activo = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    unidad_medida = relationship("UnidadMedida", back_populates="insumos")

    def __repr__(self):
        return f"<Insumo nombre={self.nombre} stock={self.stock_actual}>"
