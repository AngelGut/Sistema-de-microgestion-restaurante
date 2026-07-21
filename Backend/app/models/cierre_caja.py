from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class CierreCaja(Base):
    """
    Modelo CierreCaja - Reporte de cierre de caja del día.

    Agrega los totales de las cuentas cerradas desde el último cierre,
    agrupados por método de pago. No maneja apertura/conteo físico de
    efectivo (eso queda para una fase futura si se necesita).
    """

    __tablename__ = "cierres_caja"

    id = Column(Integer, primary_key=True, index=True)
    cajero_usuario_id = Column(
        Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True
    )
    total_efectivo = Column(Float, default=0.0, nullable=False)
    total_tarjeta = Column(Float, default=0.0, nullable=False)
    total_transferencia = Column(Float, default=0.0, nullable=False)
    total_otros = Column(Float, default=0.0, nullable=False)
    total_recaudado = Column(Float, default=0.0, nullable=False)
    total_propinas = Column(Float, default=0.0, nullable=False)
    cuentas_incluidas = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    cajero = relationship("Usuario")

    def __repr__(self):
        return f"<CierreCaja id={self.id} total={self.total_recaudado}>"
