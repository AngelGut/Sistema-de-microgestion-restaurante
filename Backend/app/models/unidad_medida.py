from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class UnidadMedida(Base):
    """
    Modelo UnidadMedida - Catálogo de unidades para insumos de inventario.

    Ej: Gramos (g), Kilogramos (kg), Litros (L), Mililitros (ml), Unidad (und)
    """

    __tablename__ = "unidades_medida"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, nullable=False)
    abreviatura = Column(String(10), nullable=False)

    insumos = relationship("Insumo", back_populates="unidad_medida")

    def __repr__(self):
        return f"<UnidadMedida nombre={self.nombre} abreviatura={self.abreviatura}>"
