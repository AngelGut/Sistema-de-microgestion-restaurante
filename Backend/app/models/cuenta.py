from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Cuenta(Base):
    """
    Modelo Cuenta - Agrupa pedidos de una mesa/mesero

    Una mesa puede tener múltiples cuentas simultáneamente
    Ej: Mesa 5 → Cuenta 1 (Lucas), Cuenta 2 (Mario), Cuenta 3 (María)

    Estados:
    - abierta: Tomando pedidos
    - pagando: Cliente pagando
    - cerrada: Pagada, historial
    """

    __tablename__ = "cuentas"

    id = Column(Integer, primary_key=True, index=True)
    mesa_id = Column(
        Integer, ForeignKey("mesas.id", ondelete="SET NULL"), nullable=True
    )  # Puede ser NULL (delivery)
    numero_secuencial = Column(Integer, nullable=False)  # Para recibos (001, 002, etc)
    nombre_cliente = Column(
        String(100), nullable=False
    )  # Quién ordena (Lucas, María, etc)
    estado = Column(
        String(20), default="abierta", nullable=False
    )  # abierta, pagando, cerrada
    total = Column(Float, default=0.0)  # Se calcula dinámicamente
    metodo_pago = Column(String(50))  # efectivo, tarjeta, qr
    propina = Column(Float, default=0.0)

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)  # Cuándo se cerró

    mesa = relationship("Mesa", back_populates="cuentas")
    pedidos = relationship("Pedido", back_populates="cuenta", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Cuenta id={self.id} mesa_id={self.mesa_id} nombre={self.nombre_cliente} estado={self.estado}>"
