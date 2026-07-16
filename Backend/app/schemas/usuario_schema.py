"""
app/schemas/usuario_schema.py

SCHEMAS = Validaciones de datos entrada/salida
Pydantic valida ANTES de que lleguen a la BD o se retornen al cliente.

Uso:
  - LoginRequest: lo que el Frontend ENVÍA al login
  - UsuarioResponse: lo que el Backend RETORNA (nunca contraseña)
  - TokenResponse: lo que retorna /auth/login (token + rol)
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal
from datetime import datetime

# ============================================================================
# REQUEST - Lo que RECIBE el backend desde Frontend
# ============================================================================


class LoginRequest(BaseModel):
    """
    Schema para POST /auth/login

    El Frontend envía esto:
    {
      "username": "mesero1",
      "password": "1234"
    }

    Pydantic valida ANTES de llegar al router.
    Si falta username o password → retorna 422 (validación error)
    """

    username: str = Field(
        ...,  # ... = required (obligatorio)
        min_length=3,
        max_length=50,
        description="Usuario único (mesero1, cocinero1, admin)",
    )
    password: str = Field(
        ...,
        min_length=4,
        max_length=100,
        description="Contraseña (minúsimo 4 caracteres)",
    )

    class Config:
        json_schema_extra = {"example": {"username": "mesero1", "password": "1234"}}


# ============================================================================
# RESPONSE - Lo que RETORNA el backend
# ============================================================================


class UsuarioResponse(BaseModel):
    """
    Schema para respuestas sobre usuarios.
    NUNCA incluye password_hash (seguridad).

    Ejemplo:
    {
      "id": 1,
      "nombre": "Juan Pérez",
      "username": "mesero1",
      "rol": "mesero",
      "activo": true
    }
    """

    id: int
    nombre: str
    username: str
    rol: Literal["mesero", "cocinero", "admin", "cajero"]
    activo: bool
    dni: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    foto_url: Optional[str] = None
    fecha_ingreso: Optional[datetime] = None

    class Config:
        from_attributes = True  # SQLAlchemy ORM → Pydantic
        json_schema_extra = {
            "example": {
                "id": 1,
                "nombre": "Juan Pérez",
                "username": "mesero1",
                "rol": "mesero",
                "activo": True,
            }
        }


class TokenResponse(BaseModel):
    """
    Schema para respuesta de login.
    Retorna el token + info del usuario.

    Ejemplo:
    {
      "token": "eyJhbGc...",
      "tipo_token": "bearer",
      "usuario": {
        "id": 1,
        "username": "mesero1",
        "rol": "mesero",
        ...
      }
    }
    """

    token: str = Field(..., description="JWT token a usar en Authorization header")
    tipo_token: str = Field(default="bearer", description="Siempre 'bearer' para HTTP")
    usuario: UsuarioResponse = Field(
        ..., description="Info del usuario que se autenticó"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "tipo_token": "bearer",
                "usuario": {
                    "id": 1,
                    "nombre": "Juan Pérez",
                    "username": "mesero1",
                    "rol": "mesero",
                    "activo": True,
                },
            }
        }


class ErrorResponse(BaseModel):
    """
    Schema para errores.
    Pydantic retorna esto automático cuando falla validación.

    Ejemplo:
    {
      "detail": "Usuario o contraseña incorrectos"
    }
    """

    detail: str

    class Config:
        json_schema_extra = {"example": {"detail": "Usuario o contraseña incorrectos"}}
