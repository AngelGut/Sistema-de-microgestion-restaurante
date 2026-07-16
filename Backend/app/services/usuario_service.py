"""
app/services/usuario_service.py

SERVICES = Lógica de negocio
- Acceden a BD a través de SQLAlchemy
- NO son routers (HTTP)
- NO validan HTTP (eso hace Pydantic)
- Hacen: hash, queries, validaciones complejas

Este archivo maneja todo lo de USUARIOS.
"""

from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models import Usuario
from datetime import datetime, timedelta
import jwt
import os

# ============================================================================
# CONFIGURACIÓN - Hash de contraseñas
# ============================================================================

# CryptContext: librería para hacer hash SEGURO de contraseñas con bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],  # Usar bcrypt (recomendado)
    deprecated="auto",  # Si hay hash viejos, los actualiza auto
)

# ============================================================================
# CONFIGURACIÓN - JWT (JSON Web Token)
# ============================================================================

# Clave secreta para firmar tokens (debería estar en .env)
# POR AHORA: string genérico. DESPUÉS: leer desde .env
SECRET_KEY = os.getenv(
    "SECRET_KEY", "clave-super-secreta-cambiar-en-produccion"  # ← CAMBIAR EN PRODUCCION
)

# Tiempo que dura un token válido (8 horas)
ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 8

# ============================================================================
# FUNCIONES AUXILIARES - Hashing
# ============================================================================


def hash_password(password: str) -> str:
    """
    Convierte contraseña en texto plano a hash bcrypt seguro.

    NUNCA guardes passwords en texto plano en BD.

    Ejemplo:
      hash_password("1234")
      → "$2b$12$Eo8uq5m7k2j9w8z3p1l4m5n6o7p8q9r0s1t2u3v4w5x6y7z8..."

    Args:
      password: texto plano del usuario

    Returns:
      hash bcrypt seguro para guardar en BD
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica que contraseña en texto plano coincide con hash en BD.

    Usa bcrypt para comparar de forma segura (timing-safe).

    Ejemplo:
      verify_password("1234", "$2b$12$Eo8uq...")
      → True o False

    Args:
      plain_password: lo que el usuario escribió
      hashed_password: lo que está en BD

    Returns:
      True si coincide, False si no
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(usuario_id: int, rol: str) -> tuple[str, datetime]:
    """
    Crea JWT token válido por 8 horas.

    El token contiene:
      - usuario_id: para saber quién es
      - rol: para saber qué puede hacer
      - exp: cuándo expira
      - iat: cuándo se creó

    Frontend guardará este token y lo mandará en Header Authorization.

    Ejemplo:
      token, expires = create_access_token(usuario_id=1, rol="mesero")
      token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
      expires = datetime(2025-01-10 18:30:00)

    Args:
      usuario_id: ID del usuario
      rol: "mesero", "cocinero", o "admin"

    Returns:
      Tupla (token_string, fecha_expiracion)
    """
    # Calcular cuándo expira el token
    expires = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRY_HOURS)

    # Data a incluir en el token
    payload = {
        "usuario_id": usuario_id,
        "rol": rol,
        "exp": expires,  # Fecha de expiración
        "iat": datetime.utcnow(),  # Fecha de creación
    }

    # Firmar token con clave secreta
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt, expires


# ============================================================================
# FUNCIONES PRINCIPALES - BD Operations
# ============================================================================


def crear_usuario(
    db: Session,
    nombre: str,
    username: str,
    password: str,
    rol: str = "mesero",
    dni: str = None,
    telefono: str = None,
    direccion: str = None,
    foto_url: str = None,
    fecha_ingreso=None,
) -> Usuario:
    """
    Crea nuevo usuario en BD.
    Hashea contraseña automático.

    NUNCA llames esto directamente del router.
    Usa el service, que valida primero.

    Args:
      db: sesión SQLAlchemy
      nombre: nombre completo
      username: usuario único
      password: texto plano (se hashea aquí)
      rol: "mesero", "cocinero", "admin"

    Returns:
      Objeto Usuario creado

    Raises:
      ValueError: si usuario ya existe
    """
    # Validar que username no existe
    usuario_existente = db.query(Usuario).filter(Usuario.username == username).first()

    if usuario_existente:
        raise ValueError(f"Usuario '{username}' ya existe")

    # Hashear contraseña
    password_hash = hash_password(password)

    # Crear objeto Usuario
    nuevo_usuario = Usuario(
        nombre=nombre,
        username=username,
        password_hash=password_hash,
        rol=rol,
        activo=True,
        dni=dni,
        telefono=telefono,
        direccion=direccion,
        foto_url=foto_url,
        fecha_ingreso=fecha_ingreso,
    )

    # Guardar en BD
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)  # Recarga desde BD (obtiene ID generado)

    return nuevo_usuario


def obtener_usuario_por_username(db: Session, username: str) -> Usuario | None:
    """
    Busca usuario por username en BD.

    Ejemplo:
      usuario = obtener_usuario_por_username(db, "mesero1")
      if usuario and verify_password("1234", usuario.password_hash):
          # Login OK
      else:
          # Login fallido

    Args:
      db: sesión SQLAlchemy
      username: username a buscar

    Returns:
      Usuario si existe, None si no
    """
    return db.query(Usuario).filter(Usuario.username == username).first()


def obtener_usuario_por_id(db: Session, usuario_id: int) -> Usuario | None:
    """
    Busca usuario por ID en BD.

    Args:
      db: sesión SQLAlchemy
      usuario_id: ID a buscar

    Returns:
      Usuario si existe, None si no
    """
    return db.query(Usuario).filter(Usuario.id == usuario_id).first()


def autenticar_usuario(db: Session, username: str, password: str) -> Usuario | None:
    """
    FUNCIÓN CRÍTICA - Valida credenciales de login.

    Pasos:
    1. Buscar usuario por username
    2. Verificar que contraseña coincide (bcrypt)
    3. Verificar que usuario está activo

    Ejemplo (desde router):
      usuario = autenticar_usuario(db, "mesero1", "1234")
      if usuario:
          token, expires = create_access_token(usuario.id, usuario.rol)
          return TokenResponse(token=token, usuario=usuario)
      else:
          raise HTTPException(401, "Usuario o contraseña incorrectos")

    Args:
      db: sesión SQLAlchemy
      username: username desde formulario
      password: contraseña desde formulario

    Returns:
      Usuario si credenciales son correctas, None si no
    """
    # Paso 1: Buscar usuario
    usuario = obtener_usuario_por_username(db, username)

    if not usuario:
        # Usuario no existe
        return None

    if not usuario.activo:
        # Usuario está desactivado
        return None

    # Paso 2: Verificar contraseña
    if not verify_password(password, usuario.password_hash):
        # Contraseña incorrecta
        return None

    # ✅ Todas las validaciones pasaron
    return usuario


# ============================================================================
# ADMINISTRACIÓN DE USUARIOS (usado por app/routers/usuario.py)
# ============================================================================


def listar_usuarios(db: Session) -> list[Usuario]:
    """Lista todos los usuarios (activos e inactivos) para el panel admin."""
    return db.query(Usuario).order_by(Usuario.nombre).all()


def obtener_usuario(db: Session, usuario_id: int) -> Usuario | None:
    """Obtiene un usuario por ID (ficha de empleado)."""
    return obtener_usuario_por_id(db, usuario_id)


def actualizar_usuario(
    db: Session,
    usuario_id: int,
    nombre: str = None,
    rol: str = None,
    password: str = None,
    dni: str = None,
    telefono: str = None,
    direccion: str = None,
    foto_url: str = None,
    fecha_ingreso=None,
) -> Usuario:
    """Actualiza datos de un usuario existente (admin)."""
    usuario = obtener_usuario_por_id(db, usuario_id)

    if not usuario:
        raise ValueError(f"Usuario {usuario_id} no existe")

    if nombre:
        usuario.nombre = nombre
    if rol:
        usuario.rol = rol
    if password:
        usuario.password_hash = hash_password(password)
    if dni is not None:
        usuario.dni = dni
    if telefono is not None:
        usuario.telefono = telefono
    if direccion is not None:
        usuario.direccion = direccion
    if foto_url is not None:
        usuario.foto_url = foto_url
    if fecha_ingreso is not None:
        usuario.fecha_ingreso = fecha_ingreso

    db.commit()
    db.refresh(usuario)

    return usuario


def cambiar_estado_usuario(db: Session, usuario_id: int, activo: bool) -> Usuario:
    """Activa o desactiva un usuario (admin). No se borra nunca (auditoría)."""
    usuario = obtener_usuario_por_id(db, usuario_id)

    if not usuario:
        raise ValueError(f"Usuario {usuario_id} no existe")

    usuario.activo = activo
    db.commit()
    db.refresh(usuario)

    return usuario


# ============================================================================
# SEED DATA - Datos iniciales para testing
# ============================================================================


def seed_usuarios(db: Session):
    """
    Crea usuarios de prueba si no existen.

    Credenciales para testing:
      - mesero1 / 1234 (rol: mesero)
      - cocinero1 / 1234 (rol: cocinero)
      - admin / 1234 (rol: admin)

    Llama esto UNA SOLA VEZ cuando inicializas la app.

    Ejemplo (en main.py):
      if __name__ == "__main__":
          from app.services.usuario_service import seed_usuarios
          seed_usuarios(SessionLocal())
    """
    usuarios_seed = [
        {
            "nombre": "Mesero Ejemplo",
            "username": "mesero1",
            "password": "1234",
            "rol": "mesero",
        },
        {
            "nombre": "Cocinero Ejemplo",
            "username": "cocinero1",
            "password": "1234",
            "rol": "cocinero",
        },
        {
            "nombre": "Administrador",
            "username": "admin",
            "password": "1234",
            "rol": "admin",
        },
        {
            "nombre": "Cajero Ejemplo",
            "username": "cajero1",
            "password": "1234",
            "rol": "cajero",
        },
    ]

    for seed in usuarios_seed:
        # Verificar que no existe
        existe = db.query(Usuario).filter(Usuario.username == seed["username"]).first()

        if not existe:
            print(f"🌱 Creando usuario: {seed['username']}")
            crear_usuario(
                db=db,
                nombre=seed["nombre"],
                username=seed["username"],
                password=seed["password"],
                rol=seed["rol"],
            )
        else:
            print(f"⏭️  Usuario ya existe: {seed['username']}")

    print("✅ Seed usuarios completado")
