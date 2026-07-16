"""
app/routers/insumo.py

ENDPOINTS INVENTARIO (Admin)
GET  /api/unidades-medida            - listar unidades
POST /api/unidades-medida            - crear unidad
GET  /api/insumos                    - listar insumos (con stock)
POST /api/insumos                    - crear insumo
PUT  /api/insumos/{id}               - actualizar (incluye ajustar stock)
PUT  /api/insumos/{id}/estado        - activar/desactivar

Las lecturas (GET) son de cualquier usuario autenticado del panel admin;
las escrituras requieren rol admin.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.insumo_service import (
    listar_unidades_medida,
    crear_unidad_medida,
    listar_insumos,
    crear_insumo,
    actualizar_insumo,
    cambiar_estado_insumo,
)
from app.utils.security import require_admin

router = APIRouter(tags=["inventario"])

# ============================================================================
# SCHEMAS
# ============================================================================


class UnidadMedidaCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=50)
    abreviatura: str = Field(..., min_length=1, max_length=10)


class InsumoCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    unidad_medida_id: int
    tipo_insumo: str | None = Field(default=None, max_length=50)
    stock_actual: float = Field(default=0.0, ge=0)
    stock_minimo: float = Field(default=0.0, ge=0)


class InsumoUpdateRequest(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    tipo_insumo: str | None = Field(default=None, max_length=50)
    unidad_medida_id: int | None = None
    stock_actual: float | None = Field(default=None, ge=0)
    stock_minimo: float | None = Field(default=None, ge=0)


class InsumoEstadoRequest(BaseModel):
    activo: bool


def _serializar_insumo(insumo) -> dict:
    return {
        "id": insumo.id,
        "nombre": insumo.nombre,
        "tipo_insumo": insumo.tipo_insumo,
        "unidad_medida_id": insumo.unidad_medida_id,
        "unidad_medida": insumo.unidad_medida.abreviatura,
        "stock_actual": insumo.stock_actual,
        "stock_minimo": insumo.stock_minimo,
        "stock_bajo": insumo.stock_actual <= insumo.stock_minimo,
        "activo": insumo.activo,
    }


# ============================================================================
# UNIDADES DE MEDIDA
# ============================================================================


@router.get("/unidades-medida", response_model=list[dict], summary="Listar unidades de medida")
def listar_unidades_endpoint(db: Session = Depends(get_db)):
    return [
        {"id": u.id, "nombre": u.nombre, "abreviatura": u.abreviatura}
        for u in listar_unidades_medida(db)
    ]


@router.post(
    "/unidades-medida",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear unidad de medida",
    description="Solo admin.",
)
def crear_unidad_endpoint(
    request: UnidadMedidaCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        unidad = crear_unidad_medida(db, request.nombre, request.abreviatura)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return {"id": unidad.id, "nombre": unidad.nombre, "abreviatura": unidad.abreviatura}


# ============================================================================
# INSUMOS
# ============================================================================


@router.get("/insumos", response_model=list[dict], summary="Listar insumos")
def listar_insumos_endpoint(db: Session = Depends(get_db)):
    return [_serializar_insumo(i) for i in listar_insumos(db)]


@router.post(
    "/insumos",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear insumo",
    description="Solo admin.",
)
def crear_insumo_endpoint(
    request: InsumoCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        insumo = crear_insumo(
            db=db,
            nombre=request.nombre,
            unidad_medida_id=request.unidad_medida_id,
            tipo_insumo=request.tipo_insumo,
            stock_actual=request.stock_actual,
            stock_minimo=request.stock_minimo,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return _serializar_insumo(insumo)


@router.put(
    "/insumos/{insumo_id}",
    response_model=dict,
    summary="Actualizar insumo (incluye ajustar stock)",
    description="Solo admin.",
)
def actualizar_insumo_endpoint(
    insumo_id: int,
    request: InsumoUpdateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        insumo = actualizar_insumo(
            db=db,
            insumo_id=insumo_id,
            nombre=request.nombre,
            tipo_insumo=request.tipo_insumo,
            unidad_medida_id=request.unidad_medida_id,
            stock_actual=request.stock_actual,
            stock_minimo=request.stock_minimo,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return _serializar_insumo(insumo)


@router.put(
    "/insumos/{insumo_id}/estado",
    response_model=dict,
    summary="Activar o desactivar insumo",
    description="Solo admin.",
)
def cambiar_estado_insumo_endpoint(
    insumo_id: int,
    request: InsumoEstadoRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        insumo = cambiar_estado_insumo(db=db, insumo_id=insumo_id, activo=request.activo)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return _serializar_insumo(insumo)
