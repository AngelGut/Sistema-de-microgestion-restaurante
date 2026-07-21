from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Pedido(Base):
    """
    Modelo Pedido - Items individuales dentro de una cuenta

    Ej: Hamburguesa x2 (sin cebolla), Coca Cola x1

    Estados:
    - espera: Recién creado, en cocina pendiente
    - en_proceso: Cocinero está preparando
    - entregado: Mesero lo lleva a la mesa
    - cancelado: Anulado (mantiene auditoría)
    """

    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    cuenta_id = Column(
        Integer, ForeignKey("cuentas.id", ondelete="CASCADE"), nullable=False
    )
    producto_id = Column(
        Integer, ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False
    )
    cantidad = Column(Integer, nullable=False)  # Cuántos
    especificaciones = Column(
        JSON, nullable=True
    )  # {sin_cebolla: true, sin_tomate: true}
    precio_unitario = Column(Float, nullable=False)  # Snapshot del precio al crear
    estado = Column(
        String(20), default="espera", nullable=False
    )  # espera, en_proceso, entregado, cancelado

    # Cancelación (auditoría)
    cancelado_por_motivo = Column(String(255), nullable=True)  # Por qué se canceló
    cancelado_por_usuario_id = Column(
        Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True
    )

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    delivered_at = Column(DateTime, nullable=True)  # Cuándo se entregó
    editado_en = Column(
        DateTime, nullable=True
    )  # Se corrigió algo (cantidad/ingredientes/adicionales) tras crearse

    cuenta = relationship("Cuenta", back_populates="pedidos")
    producto = relationship("Producto")
    cancelado_por = relationship("Usuario", foreign_keys=[cancelado_por_usuario_id])

    def __repr__(self):
        return f"<Pedido id={self.id} cuenta_id={self.cuenta_id} cantidad={self.cantidad} estado={self.estado}>"
