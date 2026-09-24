"""
app/routers/pedido.py

ENDPOINTS PEDIDO
POST /api/pedidos - crear nuevo
PUT /api/pedidos/{pedido_id} - cambiar estado (cocinero)
DELETE /api/pedidos/{pedido_id} - cancelar (mesero)
GET /api/pedidos - listar por estado (cocina)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.pedido_service import (
    crear_pedido,
    obtener_pedido,
    cambiar_estado_pedido,
    devolver_pedido,
    cancelar_pedido,
    editar_pedido,
    obtener_pedidos_por_estado,
)
from app.services.printer_service import imprimir_comanda, imprimir_anulacion
from app.websocket.manager import manager

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

# ============================================================================
# SCHEMAS
# ============================================================================


class PedidoCreateRequest(BaseModel):
    cuenta_id: int
    producto_id: int
    cantidad: int = Field(..., gt=0, description="Debe ser > 0")
    especificaciones: dict = Field(default=None, description="ej: {sin_cebolla: true}")
    adicionales_ids: list[int] = Field(
        default=None, description="IDs de extras pagados (ej: Extra queso)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "cuenta_id": 1,
                "producto_id": 5,
                "cantidad": 2,
                "especificaciones": {"sin_cebolla": True},
            }
        }


class PedidoEstadoRequest(BaseModel):
    estado: str = Field(..., description="en_proceso, entregado")

    class Config:
        json_schema_extra = {"example": {"estado": "en_proceso"}}


class PedidoEditarRequest(BaseModel):
    cantidad: int = Field(..., gt=0, description="Debe ser > 0")
    especificaciones: dict = Field(default=None, description="Reemplaza las anteriores")
    adicionales_ids: list[int] = Field(default=None, description="Reemplaza los anteriores")

    class Config:
        json_schema_extra = {
            "example": {"cantidad": 2, "especificaciones": {"sin_cebolla": True}}
        }


class PedidoCancelarRequest(BaseModel):
    motivo: str = Field(
        ..., min_length=5, max_length=255, description="Razón cancelación"
    )
    usuario_id: int = Field(default=None, description="ID del mesero que cancela")

    class Config:
        json_schema_extra = {"example": {"motivo": "Cliente cambió de idea"}}


class PedidoDevolverRequest(BaseModel):
    motivo: str = Field(
        ..., min_length=5, max_length=255, description="Motivo devolución"
    )

    class Config:
        json_schema_extra = {"example": {"motivo": "Plato frío o carne mal cocida"}}


# ============================================================================
# POST /pedidos - Crear nuevo pedido
# ============================================================================


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo pedido",
    description="Mesero agrega item a una cuenta",
)
async def crear_pedido_endpoint(
    request: PedidoCreateRequest, db: Session = Depends(get_db)
):
    """
    POST /api/pedidos
    {
      "cuenta_id": 1,
      "producto_id": 5,
      "cantidad": 2,
      "especificaciones": {"sin_cebolla": true}
    }

    Respuesta 201:
    {
      "id": 101,
      "cuenta_id": 1,
      "producto": "Hamburguesa Clásica",
      "cantidad": 2,
      "precio_unitario": 8.00,
      "especificaciones": {"sin_cebolla": true},
      "estado": "espera",
      "created_at": "2025-01-08T14:30:00"
    }

    ERROR 400:
    {
      "detail": "Cuenta 1 no existe"
    }
    """
    try:
        pedido = crear_pedido(
            db=db,
            cuenta_id=request.cuenta_id,
            producto_id=request.producto_id,
            cantidad=request.cantidad,
            especificaciones=request.especificaciones,
            adicionales_ids=request.adicionales_ids,
        )

        # Imprimir comanda
        imprimir_comanda(pedido)

        resultado = {
            "id": pedido.id,
            "cuenta_id": pedido.cuenta_id,
            "producto": pedido.producto.nombre,
            "cantidad": pedido.cantidad,
            "precio_unitario": pedido.precio_unitario,
            "especificaciones": pedido.especificaciones,
            "estado": pedido.estado,
            "created_at": pedido.created_at.isoformat(),
        }

        await manager.broadcast("pedido_creado", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# PUT /pedidos/{pedido_id} - Cambiar estado (cocinero)
# ============================================================================


@router.put(
    "/{pedido_id}",
    response_model=dict,
    summary="Cambiar estado de pedido",
    description="Cocinero marca en_proceso, entregado, etc",
)
async def cambiar_estado_pedido_endpoint(
    pedido_id: int, request: PedidoEstadoRequest, db: Session = Depends(get_db)
):
    """
    PUT /api/pedidos/101
    {"estado": "en_proceso"}

    Respuesta:
    {
      "id": 101,
      "producto": "Hamburguesa Clásica",
      "estado": "en_proceso",
      "updated_at": "2025-01-08T14:32:00"
    }

    ERROR 400 - Transición inválida:
    {
      "detail": "No se puede cambiar de 'espera' a 'cancelado'"
    }

    ERROR 404:
    {
      "detail": "Pedido 101 no existe"
    }
    """
    pedido = obtener_pedido(db, pedido_id)

    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido {pedido_id} no existe",
        )

    try:
        pedido_actualizado = cambiar_estado_pedido(
            db=db, pedido_id=pedido_id, nuevo_estado=request.estado
        )

        resultado = {
            "id": pedido_actualizado.id,
            "producto": pedido_actualizado.producto.nombre,
            "estado": pedido_actualizado.estado,
            "updated_at": pedido_actualizado.updated_at.isoformat(),
        }

        await manager.broadcast("pedido_actualizado", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# POST /pedidos/{pedido_id}/devolver - Devolver pedido (mesero)
# ============================================================================


@router.post(
    "/{pedido_id}/devolver",
    response_model=dict,
    summary="Devolver pedido a cocina",
    description="Mesero devuelve un pedido entregado con una nota de motivo para que cocina lo rehaga con alta prioridad",
)
async def devolver_pedido_endpoint(
    pedido_id: int, request: PedidoDevolverRequest, db: Session = Depends(get_db)
):
    try:
        pedido_devuelto = devolver_pedido(db=db, pedido_id=pedido_id, motivo=request.motivo)

        resultado = {
            "id": pedido_devuelto.id,
            "producto": pedido_devuelto.producto.nombre,
            "estado": pedido_devuelto.estado,
            "motivo_devolucion": request.motivo,
            "updated_at": pedido_devuelto.updated_at.isoformat(),
        }

        await manager.broadcast("pedido_actualizado", resultado)
        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# PUT /pedidos/{pedido_id}/editar - Corregir pedido (mesero)
# ============================================================================


@router.put(
    "/{pedido_id}/editar",
    response_model=dict,
    summary="Editar pedido ya enviado",
    description="Corrige cantidad/ingredientes/adicionales de un pedido que aún no fue entregado. Marca al ticket como editado para que cocina lo note.",
)
async def editar_pedido_endpoint(
    pedido_id: int, request: PedidoEditarRequest, db: Session = Depends(get_db)
):
    """
    PUT /api/pedidos/101/editar
    {
      "cantidad": 2,
      "especificaciones": {"sin_cebolla": true},
      "adicionales_ids": [3]
    }

    ERROR 400 - ya no editable:
    {
      "detail": "No se puede editar un pedido en estado 'entregado'"
    }
    """
    pedido = obtener_pedido(db, pedido_id)

    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido {pedido_id} no existe",
        )

    try:
        pedido_editado = editar_pedido(
            db=db,
            pedido_id=pedido_id,
            cantidad=request.cantidad,
            especificaciones=request.especificaciones,
            adicionales_ids=request.adicionales_ids,
        )

        resultado = {
            "id": pedido_editado.id,
            "cuenta_id": pedido_editado.cuenta_id,
            "producto": pedido_editado.producto.nombre,
            "cantidad": pedido_editado.cantidad,
            "precio_unitario": pedido_editado.precio_unitario,
            "especificaciones": pedido_editado.especificaciones,
            "estado": pedido_editado.estado,
            "editado_en": pedido_editado.editado_en.isoformat(),
        }

        await manager.broadcast("pedido_editado", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# DELETE /pedidos/{pedido_id} - Cancelar pedido (mesero)
# ============================================================================


@router.delete(
    "/{pedido_id}",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Cancelar pedido",
    description="Mesero cancela item con motivo (auditoría)",
)
async def cancelar_pedido_endpoint(
    pedido_id: int, request: PedidoCancelarRequest, db: Session = Depends(get_db)
):
    """
    DELETE /api/pedidos/101
    {"motivo": "Cliente cambió de idea"}

    Respuesta:
    {
      "id": 101,
      "producto": "Hamburguesa Clásica",
      "estado": "cancelado",
      "motivo": "Cliente cambió de idea",
      "cancelado_por": "mesero1",
      "updated_at": "2025-01-08T14:35:00"
    }

    ERROR 400 - Motivo muy corto:
    {
      "detail": "Motivo debe tener mínimo 5 caracteres"
    }

    ERROR 400 - Ya entregado:
    {
      "detail": "No se puede cancelar pedido en estado 'entregado'"
    }
    """
    pedido = obtener_pedido(db, pedido_id)

    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido {pedido_id} no existe",
        )

    try:
        pedido_cancelado = cancelar_pedido(
            db=db,
            pedido_id=pedido_id,
            motivo=request.motivo,
            usuario_id=request.usuario_id,
        )

        # Imprimir anulación
        imprimir_anulacion(pedido_cancelado, request.motivo)

        resultado = {
            "id": pedido_cancelado.id,
            "producto": pedido_cancelado.producto.nombre,
            "estado": pedido_cancelado.estado,
            "motivo": pedido_cancelado.cancelado_por_motivo,
            "cancelado_por_usuario_id": pedido_cancelado.cancelado_por_usuario_id,
            "updated_at": pedido_cancelado.updated_at.isoformat(),
        }

        await manager.broadcast("pedido_cancelado", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# GET /pedidos?estado=espera - Listar por estado (cocina)
# ============================================================================


@router.get(
    "",
    response_model=list[dict],
    summary="Listar pedidos por estado",
    description="Cocina ve comandas pendientes",
)
def listar_pedidos_por_estado(estado: str = "espera", db: Session = Depends(get_db)):
    """
    GET /api/pedidos?estado=espera
    GET /api/pedidos?estado=espera,en_proceso  (acepta varios estados separados por coma)

    Respuesta:
    [
      {
        "id": 101,
        "mesa": 5,
        "cuenta": "Lucas",
        "producto": "Hamburguesa Clásica",
        "cantidad": 2,
        "especificaciones": {"sin_cebolla": true},
        "estado": "espera",
        "created_at": "2025-01-08T14:30:00",
        "tiempo_espera_minutos": 5
      },
      {
        "id": 102,
        "mesa": 5,
        "cuenta": "Lucas",
        "producto": "Coca Cola 1L",
        "cantidad": 1,
        "especificaciones": null,
        "estado": "espera",
        "created_at": "2025-01-08T14:31:00",
        "tiempo_espera_minutos": 4
      }
    ]
    """
    from datetime import datetime, timedelta

    estados = [e.strip() for e in estado.split(",") if e.strip()]
    pedidos = obtener_pedidos_por_estado(db, estados)

    ahora = datetime.utcnow()

    resultado = []
    for pedido in pedidos:
        tiempo_espera = (ahora - pedido.created_at).total_seconds() / 60

        resultado.append(
            {
                "id": pedido.id,
                "mesa": pedido.cuenta.mesa.numero if pedido.cuenta.mesa else "Delivery",
                "cuenta": pedido.cuenta.nombre_cliente,
                "producto": pedido.producto.nombre,
                "cantidad": pedido.cantidad,
                "especificaciones": pedido.especificaciones,
                "estado": pedido.estado,
                "created_at": pedido.created_at.isoformat(),
                "tiempo_espera_minutos": round(tiempo_espera, 1),
                "editado_en": pedido.editado_en.isoformat() if pedido.editado_en else None,
            }
        )

    return resultado
