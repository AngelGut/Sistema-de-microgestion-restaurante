"""
app/routers/categoria.py

ENDPOINTS CATEGORIA (Admin)
POST /api/categorias - crear nueva
PUT  /api/categorias/{id} - actualizar

Los GET (listar, productos por categoría) viven en app/routers/producto.py.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.producto_service import crear_categoria, actualizar_categoria
from app.utils.security import require_admin

router = APIRouter(prefix="/categorias", tags=["categorias"])

# ============================================================================
# SCHEMAS
# ============================================================================


class CategoriaCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    orden: int = Field(default=0)


class CategoriaUpdateRequest(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    orden: int | None = None


# ============================================================================
# POST /categorias - Crear categoría (admin)
# ============================================================================


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear categoría",
    description="Solo admin.",
)
def crear_categoria_endpoint(
    request: CategoriaCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    categoria = crear_categoria(db=db, nombre=request.nombre, orden=request.orden)
    return {"id": categoria.id, "nombre": categoria.nombre, "orden": categoria.orden}


# ============================================================================
# PUT /categorias/{id} - Actualizar categoría (admin)
# ============================================================================


@router.put(
    "/{categoria_id}",
    response_model=dict,
    summary="Actualizar categoría",
    description="Solo admin.",
)
def actualizar_categoria_endpoint(
    categoria_id: int,
    request: CategoriaUpdateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        categoria = actualizar_categoria(
            db=db, categoria_id=categoria_id, nombre=request.nombre, orden=request.orden
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {"id": categoria.id, "nombre": categoria.nombre, "orden": categoria.orden}
