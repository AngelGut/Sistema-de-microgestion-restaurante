from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Mesa(Base):
    """
    Modelo Mesa - Mesas físicas del restaurante

    Estados:
    - disponible: Sin clientes
    - ocupada: Tiene cuentas activas
    - mantenimiento: No disponible
    """

    __tablename__ = "mesas"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(Integer, unique=True, nullable=False, index=True)  # 1-20
    capacidad = Column(Integer, nullable=False)  # Personas que caben
    estado = Column(
        String(20), default="disponible", nullable=False
    )  # disponible, ocupada, mantenimiento

    # Auditoría
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cuentas = relationship("Cuenta", back_populates="mesa")

    def __repr__(self):
        return f"<Mesa numero={self.numero} estado={self.estado} capacidad={self.capacidad}>"
