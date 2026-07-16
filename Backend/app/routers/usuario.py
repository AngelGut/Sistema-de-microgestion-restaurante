"""
app/routers/usuario.py

ENDPOINTS USUARIO (Admin)
GET    /api/usuarios          - listar todos
POST   /api/usuarios          - crear nuevo
PUT    /api/usuarios/{id}     - actualizar (nombre, rol, password)
PUT    /api/usuarios/{id}/estado - activar/desactivar

Todos requieren rol admin.
"""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.usuario_schema import UsuarioResponse
from app.services.usuario_service import (
    crear_usuario,
    listar_usuarios,
    obtener_usuario,
    actualizar_usuario,
    cambiar_estado_usuario,
)
from app.utils.security import require_admin

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

# ============================================================================
# SCHEMAS
# ============================================================================


class UsuarioCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=100)
    rol: str = Field(..., pattern="^(mesero|cocinero|admin|cajero)$")
    dni: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    direccion: str | None = Field(default=None, max_length=255)
    foto_url: str | None = Field(default=None, max_length=500)
    fecha_ingreso: datetime | None = None

    class Config:
        json_schema_extra = {
            "example": {
                "nombre": "Juan Pérez",
                "username": "mesero2",
                "password": "1234",
                "rol": "mesero",
            }
        }


class UsuarioUpdateRequest(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    rol: str | None = Field(default=None, pattern="^(mesero|cocinero|admin|cajero)$")
    password: str | None = Field(default=None, min_length=4, max_length=100)
    dni: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    direccion: str | None = Field(default=None, max_length=255)
    foto_url: str | None = Field(default=None, max_length=500)
    fecha_ingreso: datetime | None = None


class UsuarioEstadoRequest(BaseModel):
    activo: bool


# ============================================================================
# GET /usuarios - Listar todos
# ============================================================================


@router.get(
    "",
    response_model=list[UsuarioResponse],
    summary="Listar todos los usuarios",
    description="Solo admin. Incluye activos e inactivos.",
)
def listar_usuarios_endpoint(
    db: Session = Depends(get_db), _admin=Depends(require_admin)
):
    return listar_usuarios(db)


# ============================================================================
# GET /usuarios/{id} - Obtener uno (ficha de empleado)
# ============================================================================


@router.get(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Obtener usuario por ID",
    description="Solo admin.",
)
def obtener_usuario_endpoint(
    usuario_id: int, db: Session = Depends(get_db), _admin=Depends(require_admin)
):
    usuario = obtener_usuario(db, usuario_id)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Usuario {usuario_id} no existe"
        )
    return usuario


# ============================================================================
# POST /usuarios - Crear nuevo
# ============================================================================


@router.post(
    "",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo usuario",
    description="Solo admin.",
)
def crear_usuario_endpoint(
    request: UsuarioCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        return crear_usuario(
            db=db,
            nombre=request.nombre,
            username=request.username,
            password=request.password,
            rol=request.rol,
            dni=request.dni,
            telefono=request.telefono,
            direccion=request.direccion,
            foto_url=request.foto_url,
            fecha_ingreso=request.fecha_ingreso,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# PUT /usuarios/{id} - Actualizar
# ============================================================================


@router.put(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Actualizar usuario",
    description="Solo admin. Actualiza nombre, rol y/o password.",
)
def actualizar_usuario_endpoint(
    usuario_id: int,
    request: UsuarioUpdateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        return actualizar_usuario(
            db=db,
            usuario_id=usuario_id,
            nombre=request.nombre,
            rol=request.rol,
            password=request.password,
            dni=request.dni,
            telefono=request.telefono,
            direccion=request.direccion,
            foto_url=request.foto_url,
            fecha_ingreso=request.fecha_ingreso,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# ============================================================================
# PUT /usuarios/{id}/estado - Activar/Desactivar
# ============================================================================


@router.put(
    "/{usuario_id}/estado",
    response_model=UsuarioResponse,
    summary="Activar o desactivar usuario",
    description="Solo admin.",
)
def cambiar_estado_usuario_endpoint(
    usuario_id: int,
    request: UsuarioEstadoRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        return cambiar_estado_usuario(db=db, usuario_id=usuario_id, activo=request.activo)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
