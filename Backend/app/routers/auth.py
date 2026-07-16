"""
app/routers/auth.py

ROUTERS = Endpoints HTTP
- Reciben requests HTTP
- Validan con Pydantic Schemas
- Llaman a Services para lógica
- Retornan responses

Este router maneja AUTENTICACIÓN.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.models import Usuario
from app.schemas.usuario_schema import LoginRequest, TokenResponse, UsuarioResponse
from app.services.usuario_service import autenticar_usuario, create_access_token
from app.utils.security import get_current_user

# ============================================================================
# CREAR ROUTER
# ============================================================================

router = APIRouter(
    prefix="/auth",  # Todos los endpoints aquí usan /api/auth/*
    tags=["autenticación"],  # Para Swagger docs
)

# ============================================================================
# ENDPOINT: POST /auth/login
# ============================================================================


@router.post(
    "/login",
    response_model=TokenResponse,  # Pydantic valida output también
    status_code=status.HTTP_200_OK,
    summary="Iniciar sesión",
    description="Valida credenciales y retorna JWT token",
)
def login(
    credenciales: LoginRequest,  # ← Pydantic valida entrada automático
    db: Session = Depends(get_db),  # ← FastAPI inyecta sesión BD
):
    """
    ENDPOINT DE LOGIN - El corazón de la autenticación.

    Flujo:
    1. Frontend envía username + password (LoginRequest validado por Pydantic)
    2. Este endpoint llama a autenticar_usuario(service)
    3. Si OK → crea token JWT
    4. Si NO → retorna error 401
    5. Frontend recibe token, lo guarda en localStorage
    6. Frontend incluye token en header Authorization de próximas requests

    Ejemplo de request (desde Frontend):
    POST http://localhost:8000/api/auth/login
    {
      "username": "mesero1",
      "password": "1234"
    }

    Ejemplo de response (200 OK):
    {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "tipo_token": "bearer",
      "usuario": {
        "id": 1,
        "nombre": "Mesero Ejemplo",
        "username": "mesero1",
        "rol": "mesero",
        "activo": true
      }
    }

    Ejemplo de response (401 Unauthorized):
    {
      "detail": "Usuario o contraseña incorrectos"
    }

    Args:
      credenciales: LoginRequest (username + password)
      db: Sesión SQLAlchemy inyectada por FastAPI

    Returns:
      TokenResponse con token + info usuario

    Raises:
      HTTPException 401: si credenciales inválidas
    """

    # ========================================================================
    # PASO 1: Validar credenciales
    # ========================================================================
    # Llamar al service que hace la lógica
    usuario = autenticar_usuario(
        db=db, username=credenciales.username, password=credenciales.password
    )

    # Si autenticar_usuario retorna None = credenciales inválidas
    if not usuario:
        # Retornar error 401 (Unauthorized)
        # Deliberadamente vago ("Usuario o contraseña incorrectos")
        # para no revelar si existe el usuario o no (seguridad)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},  # Header estándar HTTP
        )

    # ========================================================================
    # PASO 2: Crear JWT token
    # ========================================================================
    # Token válido por 8 horas
    token, expires = create_access_token(usuario_id=usuario.id, rol=usuario.rol)

    # ========================================================================
    # PASO 3: Retornar respuesta
    # ========================================================================
    # TokenResponse validará que retornamos lo correcto
    return TokenResponse(
        token=token,
        tipo_token="bearer",  # Estándar HTTP
        usuario=UsuarioResponse.from_orm(usuario),  # Convertir ORM → Pydantic
    )


# ============================================================================
# ENDPOINT HELPER: GET /auth/me (OPCIONAL, para después)
# ============================================================================


@router.get(
    "/me",
    response_model=UsuarioResponse,
    summary="Obtener info del usuario autenticado",
    description="Requiere token en Authorization header",
)
def obtener_usuario_actual(usuario: Usuario = Depends(get_current_user)):
    """
    Endpoint para que Frontend verifique quién está logueado.

    Requiere header:
    Authorization: Bearer <token>

    Retorna info del usuario actual sin exponer contraseña.
    """
    return usuario
