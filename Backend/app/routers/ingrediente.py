"""
app/routers/ingrediente.py

ENDPOINTS INGREDIENTE (Admin)
GET    /api/ingredientes/catalogo - nombres únicos ya usados (sugerencias)
POST   /api/productos/{producto_id}/ingredientes - agregar ingrediente
DELETE /api/ingredientes/{id} - eliminar ingrediente
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.producto_service import (
    agregar_ingrediente,
    eliminar_ingrediente,
    listar_catalogo_ingredientes,
)
from app.utils.security import require_admin

router = APIRouter(tags=["ingredientes"])

# ============================================================================
# SCHEMAS
# ============================================================================


class IngredienteCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)


# ============================================================================
# GET /ingredientes/catalogo - Nombres únicos ya usados (admin)
# ============================================================================


@router.get(
    "/ingredientes/catalogo",
    response_model=list[str],
    summary="Nombres de ingredientes ya usados",
    description="Solo admin. Para sugerir/reusar en vez de reescribir en cada producto.",
)
def listar_catalogo_ingredientes_endpoint(
    db: Session = Depends(get_db), _admin=Depends(require_admin)
):
    return listar_catalogo_ingredientes(db)


# ============================================================================
# POST /productos/{producto_id}/ingredientes - Agregar ingrediente (admin)
# ============================================================================


@router.post(
    "/productos/{producto_id}/ingredientes",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar ingrediente a producto",
    description="Solo admin.",
)
def agregar_ingrediente_endpoint(
    producto_id: int,
    request: IngredienteCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        ingrediente = agregar_ingrediente(
            db=db, producto_id=producto_id, nombre=request.nombre
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return {
        "id": ingrediente.id,
        "producto_id": ingrediente.producto_id,
        "nombre": ingrediente.nombre,
    }


# ============================================================================
# DELETE /ingredientes/{id} - Eliminar ingrediente (admin)
# ============================================================================


@router.delete(
    "/ingredientes/{ingrediente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar ingrediente",
    description="Solo admin.",
)
def eliminar_ingrediente_endpoint(
    ingrediente_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        eliminar_ingrediente(db=db, ingrediente_id=ingrediente_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
