from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.config.database import Base


class Usuario(Base):
    """
    Modelo Usuario - Usuarios del sistema (mesero, cocinero, admin, cajero)

    Roles:
    - mesero: Puede tomar pedidos, ver cuentas, cerrar
    - cocinero: Ve comandas, cambia estados
    - admin: Acceso total, gestiona productos/usuarios
    - cajero: Cierre de caja (a partir de Fase 3)

    También guarda los datos de RR.HH. del empleado (no hay tabla separada).
    """

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    rol = Column(String(20), nullable=False)  # mesero, cocinero, admin, cajero
    activo = Column(Boolean, default=True)

    # Datos de RR.HH. (opcionales)
    dni = Column(String(20), nullable=True)
    telefono = Column(String(20), nullable=True)
    direccion = Column(String(255), nullable=True)
    foto_url = Column(String(500), nullable=True)
    fecha_ingreso = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Usuario id={self.id} username={self.username} rol={self.rol}>"
