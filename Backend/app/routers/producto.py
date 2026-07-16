"""
app/routers/producto.py

ENDPOINTS PRODUCTO
GET /api/productos - listar todos
GET /api/productos/{producto_id} - obtener uno
GET /api/categorias - listar categorías
GET /api/categorias/{categoria_id}/productos - productos por categoría
"""

import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.producto_service import (
    obtener_todos_productos,
    obtener_producto,
    obtener_productos_por_categoria,
    obtener_todas_categorias,
    obtener_categoria,
    obtener_ingredientes_producto,
    obtener_adicionales_producto,
    crear_producto,
    actualizar_producto,
    desactivar_producto,
    activar_producto,
    actualizar_imagen_producto,
)
from app.utils.security import require_admin

router = APIRouter(tags=["productos"])

# ============================================================================
# SCHEMAS (admin)
# ============================================================================


class ProductoCreateRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=150)
    precio: float = Field(..., gt=0)
    categoria_id: int
    descripcion: str | None = Field(default=None, max_length=500)


class ProductoUpdateRequest(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=150)
    precio: float | None = Field(default=None, gt=0)
    descripcion: str | None = Field(default=None, max_length=500)

# ============================================================================
# GET /productos - Listar todos los productos
# ============================================================================


@router.get(
    "/productos",
    response_model=list[dict],
    summary="Listar todos los productos",
    description="Retorna menú completo disponible",
)
def listar_productos(db: Session = Depends(get_db)):
    """
    GET /api/productos

    Respuesta:
    [
      {
        "id": 1,
        "nombre": "Hamburguesa Clásica",
        "categoria": "Hamburguesas",
        "precio": 8.00,
        "descripcion": "Pan, carne, lechuga, tomate",
        "activo": true
      },
      {
        "id": 2,
        "nombre": "Hamburguesa Doble",
        "categoria": "Hamburguesas",
        "precio": 12.00,
        "descripcion": "Dos carnes, todo lo demás",
        "activo": true
      },
      ...
    ]
    """
    productos = obtener_todos_productos(db, solo_activos=True)

    resultado = []
    for prod in productos:
        resultado.append(
            {
                "id": prod.id,
                "nombre": prod.nombre,
                "categoria": prod.categoria.nombre,
                "categoria_id": prod.categoria_id,
                "precio": prod.precio,
                "descripcion": prod.descripcion,
                "imagen_url": prod.imagen_url,
                "activo": prod.activo,
            }
        )

    return resultado


# ============================================================================
# GET /productos/todos - Listar todos los productos, incluidos inactivos (admin)
# ============================================================================


@router.get(
    "/productos/todos",
    response_model=list[dict],
    summary="Listar todos los productos (activos e inactivos)",
    description="Solo admin. Para el panel de gestión de menú.",
)
def listar_todos_productos_endpoint(
    db: Session = Depends(get_db), _admin=Depends(require_admin)
):
    productos = obtener_todos_productos(db, solo_activos=False)

    resultado = []
    for prod in productos:
        resultado.append(
            {
                "id": prod.id,
                "nombre": prod.nombre,
                "categoria": prod.categoria.nombre,
                "categoria_id": prod.categoria_id,
                "precio": prod.precio,
                "descripcion": prod.descripcion,
                "imagen_url": prod.imagen_url,
                "activo": prod.activo,
            }
        )

    return resultado


# ============================================================================
# GET /productos/{producto_id} - Obtener un producto con ingredientes
# ============================================================================


@router.get(
    "/productos/{producto_id}",
    response_model=dict,
    summary="Obtener producto con especificaciones",
    description="Retorna producto + ingredientes (opciones de personalización)",
)
def obtener_producto_endpoint(producto_id: int, db: Session = Depends(get_db)):
    """
    GET /api/productos/1

    Respuesta:
    {
      "id": 1,
      "nombre": "Hamburguesa Clásica",
      "categoria": "Hamburguesas",
      "precio": 8.00,
      "descripcion": "Pan, carne, lechuga, tomate",
      "activo": true,
      "ingredientes": [
        {
          "id": 1,
          "nombre": "Sin cebolla"
        },
        {
          "id": 2,
          "nombre": "Sin tomate"
        },
        {
          "id": 3,
          "nombre": "Extra picante"
        }
      ]
    }

    ERROR 404:
    {
      "detail": "Producto 1 no existe"
    }
    """
    producto = obtener_producto(db, producto_id)

    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto {producto_id} no existe",
        )

    ingredientes = obtener_ingredientes_producto(db, producto_id)
    adicionales = obtener_adicionales_producto(db, producto_id)

    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "categoria": producto.categoria.nombre,
        "categoria_id": producto.categoria_id,
        "precio": producto.precio,
        "descripcion": producto.descripcion,
        "imagen_url": producto.imagen_url,
        "activo": producto.activo,
        "ingredientes": [{"id": ing.id, "nombre": ing.nombre} for ing in ingredientes],
        "adicionales": [
            {"id": a.id, "nombre": a.nombre, "precio_extra": a.precio_extra}
            for a in adicionales
        ],
    }


# ============================================================================
# GET /categorias - Listar todas las categorías
# ============================================================================


@router.get(
    "/categorias",
    response_model=list[dict],
    summary="Listar todas las categorías",
    description="Retorna menú de categorías ordenadas",
)
def listar_categorias(db: Session = Depends(get_db)):
    """
    GET /api/categorias

    Respuesta:
    [
      {
        "id": 1,
        "nombre": "Hamburguesas",
        "orden": 1,
        "productos_count": 3
      },
      {
        "id": 2,
        "nombre": "Tacos",
        "orden": 2,
        "productos_count": 5
      },
      {
        "id": 3,
        "nombre": "Bebidas",
        "orden": 3,
        "productos_count": 8
      },
      {
        "id": 4,
        "nombre": "Postres",
        "orden": 4,
        "productos_count": 4
      }
    ]
    """
    categorias = obtener_todas_categorias(db)

    resultado = []
    for cat in categorias:
        productos_count = len([p for p in cat.productos if p.activo])

        resultado.append(
            {
                "id": cat.id,
                "nombre": cat.nombre,
                "orden": cat.orden,
                "productos_count": productos_count,
            }
        )

    return resultado


# ============================================================================
# GET /categorias/{categoria_id}/productos - Productos por categoría
# ============================================================================


@router.get(
    "/categorias/{categoria_id}/productos",
    response_model=list[dict],
    summary="Obtener productos de una categoría",
    description="Retorna menú de una categoría específica",
)
def obtener_productos_categoria_endpoint(
    categoria_id: int, db: Session = Depends(get_db)
):
    """
    GET /api/categorias/1/productos

    Respuesta:
    [
      {
        "id": 1,
        "nombre": "Hamburguesa Clásica",
        "precio": 8.00,
        "descripcion": "Pan, carne, lechuga, tomate",
        "activo": true
      },
      {
        "id": 2,
        "nombre": "Hamburguesa Doble",
        "precio": 12.00,
        "descripcion": "Dos carnes, todo lo demás",
        "activo": true
      },
      ...
    ]

    ERROR 404:
    {
      "detail": "Categoría 1 no existe"
    }
    """
    categoria = obtener_categoria(db, categoria_id)

    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Categoría {categoria_id} no existe",
        )

    productos = obtener_productos_por_categoria(db, categoria_id)

    resultado = []
    for prod in productos:
        resultado.append(
            {
                "id": prod.id,
                "nombre": prod.nombre,
                "precio": prod.precio,
                "descripcion": prod.descripcion,
                "activo": prod.activo,
            }
        )

    return resultado


# ============================================================================
# POST /productos - Crear producto (admin)
# ============================================================================


@router.post(
    "/productos",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear producto",
    description="Solo admin.",
)
def crear_producto_endpoint(
    request: ProductoCreateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    if not obtener_categoria(db, request.categoria_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Categoría {request.categoria_id} no existe",
        )

    producto = crear_producto(
        db=db,
        nombre=request.nombre,
        precio=request.precio,
        categoria_id=request.categoria_id,
        descripcion=request.descripcion,
    )

    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "categoria": producto.categoria.nombre,
        "categoria_id": producto.categoria_id,
        "precio": producto.precio,
        "descripcion": producto.descripcion,
        "imagen_url": producto.imagen_url,
        "activo": producto.activo,
    }


# ============================================================================
# PUT /productos/{producto_id} - Actualizar producto (admin)
# ============================================================================


@router.put(
    "/productos/{producto_id}",
    response_model=dict,
    summary="Actualizar producto",
    description="Solo admin.",
)
def actualizar_producto_endpoint(
    producto_id: int,
    request: ProductoUpdateRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        producto = actualizar_producto(
            db=db,
            producto_id=producto_id,
            nombre=request.nombre,
            precio=request.precio,
            descripcion=request.descripcion,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "categoria": producto.categoria.nombre,
        "categoria_id": producto.categoria_id,
        "precio": producto.precio,
        "descripcion": producto.descripcion,
        "imagen_url": producto.imagen_url,
        "activo": producto.activo,
    }


# ============================================================================
# DELETE /productos/{producto_id} - Desactivar producto (admin, soft delete)
# ============================================================================


@router.delete(
    "/productos/{producto_id}",
    response_model=dict,
    summary="Desactivar producto",
    description="Solo admin. Soft delete (no se borra de la BD).",
)
def desactivar_producto_endpoint(
    producto_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        producto = desactivar_producto(db=db, producto_id=producto_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {"id": producto.id, "nombre": producto.nombre, "activo": producto.activo}


# ============================================================================
# POST /productos/{producto_id}/activar - Reactivar producto (admin)
# ============================================================================


@router.post(
    "/productos/{producto_id}/activar",
    response_model=dict,
    summary="Reactivar producto",
    description="Solo admin.",
)
def activar_producto_endpoint(
    producto_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    try:
        producto = activar_producto(db=db, producto_id=producto_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {"id": producto.id, "nombre": producto.nombre, "activo": producto.activo}


# ============================================================================
# POST /productos/{producto_id}/foto - Subir foto del producto (admin)
# ============================================================================

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "static")
EXTENSIONES_PERMITIDAS = {".jpg", ".jpeg", ".png", ".webp"}


@router.post(
    "/productos/{producto_id}/foto",
    response_model=dict,
    summary="Subir foto del producto",
    description="Solo admin. Acepta jpg/jpeg/png/webp.",
)
async def subir_foto_producto_endpoint(
    producto_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    if not obtener_producto(db, producto_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto {producto_id} no existe",
        )

    extension = os.path.splitext(file.filename or "")[1].lower()
    if extension not in EXTENSIONES_PERMITIDAS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato no soportado. Usa jpg, png o webp.",
        )

    nombre_archivo = f"{producto_id}_{uuid.uuid4().hex}{extension}"
    ruta_destino = os.path.join(STATIC_DIR, "productos", nombre_archivo)

    contenido = await file.read()
    with open(ruta_destino, "wb") as f:
        f.write(contenido)

    imagen_url = f"/static/productos/{nombre_archivo}"
    producto = actualizar_imagen_producto(db, producto_id, imagen_url)

    return {"id": producto.id, "imagen_url": producto.imagen_url}
