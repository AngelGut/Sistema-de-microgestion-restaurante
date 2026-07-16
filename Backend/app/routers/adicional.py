"""
app/routers/adicional.py

ENDPOINTS ADICIONAL (extras pagados de un producto)
GET    /api/adicionales/catalogo - nombres únicos ya usados (sugerencias)
POST   /api/productos/{producto_id}/adicionales - agregar adicional
DELETE /api/adicionales/{id} - eliminar adicional
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.producto_service import (
    agregar_adicional,
    eliminar_adicional,
    listar_catalogo_adicionales,
)
from app.utils.security import require_admin

router = APIRouter(tags=["adicionales"])

# ============================================================================
# SCHEMAS
# ============================================================================


class AdicionalCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    precio_extra: float = Field(..., gt=0)


# ============================================================================
# GET /adicionales/catalogo - Nombres únicos ya usados (admin)
# ============================================================================


@router.get(
    "/adicionales/catalogo",
    response_model=list[dict],
    summary="Nombres de adicionales ya usados",
    description="Solo admin. Nombre + precio sugerido, para reusar en vez de reescribir.",
)
def listar_catalogo_adicionales_endpoint(
    db: Session = Depends(get_db), _admin=Depends(require_admin)
):
    return listar_catalogo_adicionales(db)


# ============================================================================
# POST /productos/{producto_id}/adicionales - Agregar adicional (admin)
# ============================================================================


@router.post(
    "/productos/{producto_id}/adicionales",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar adicional pagado a un producto",
    description="Solo admin.",
)
def agregar_adicional_endpoint(
    producto_id: int,
    request: AdicionalCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        adicional = agregar_adicional(
            db=db,
            producto_id=producto_id,
            nombre=request.nombre,
            precio_extra=request.precio_extra,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return {
        "id": adicional.id,
        "producto_id": adicional.producto_id,
        "nombre": adicional.nombre,
        "precio_extra": adicional.precio_extra,
    }


# ============================================================================
# DELETE /adicionales/{id} - Eliminar adicional (admin)
# ============================================================================


@router.delete(
    "/adicionales/{adicional_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar adicional",
    description="Solo admin.",
)
def eliminar_adicional_endpoint(
    adicional_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        eliminar_adicional(db=db, adicional_id=adicional_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
