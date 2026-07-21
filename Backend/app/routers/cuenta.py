"""
app/routers/cuenta.py

ENDPOINTS CUENTA
POST /api/cuentas - crear nueva
GET /api/cuentas/{cuenta_id} - obtener con pedidos
POST /api/cuentas/{cuenta_id}/cerrar - cerrar (pagar)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.cuenta_service import (
    crear_cuenta,
    obtener_cuenta,
    obtener_cuenta_con_pedidos,
    puede_cerrar_cuenta,
    cerrar_cuenta,
    calcular_total_cuenta,
    listar_cuentas_por_estado,
    actualizar_cuenta,
)
from app.services.mesa_service import actualizar_estado_mesa
from app.services.printer_service import imprimir_comprobante
from app.websocket.manager import manager

router = APIRouter(prefix="/cuentas", tags=["cuentas"])

# ============================================================================
# SCHEMAS
# ============================================================================


class CuentaCreateRequest(BaseModel):
    mesa_id: int
    nombre_cliente: str = Field(..., min_length=2, max_length=100)

    class Config:
        json_schema_extra = {"example": {"mesa_id": 5, "nombre_cliente": "Lucas"}}


class CuentaCerrarRequest(BaseModel):
    metodo_pago: str = Field(default="efectivo", description="efectivo, tarjeta, transferencia")
    propina: float = Field(default=0.0, ge=0)

    class Config:
        json_schema_extra = {"example": {"metodo_pago": "efectivo", "propina": 2.00}}


class CuentaUpdateRequest(BaseModel):
    nombre_cliente: str = Field(..., min_length=2, max_length=100)

    class Config:
        json_schema_extra = {"example": {"nombre_cliente": "Lucas Pérez"}}


# ============================================================================
# GET /cuentas?estado=abierta - Listar cuentas de todas las mesas
# ============================================================================


@router.get(
    "",
    response_model=list[dict],
    summary="Listar cuentas por estado",
    description="Todas las cuentas del sistema en cierto estado (default: abierta)",
)
def listar_cuentas_endpoint(estado: str = "abierta", db: Session = Depends(get_db)):
    """
    GET /api/cuentas?estado=abierta

    Respuesta:
    [
      {
        "id": 1,
        "mesa_id": 5,
        "nombre_cliente": "Lucas",
        "total": 19.00,
        "estado": "abierta",
        "created_at": "2025-01-08T14:30:00"
      },
      ...
    ]
    """
    cuentas = listar_cuentas_por_estado(db, estado)

    # NOTA: Cuenta.total en la BD solo se recalcula y guarda al cerrar
    # (cerrar_cuenta). Para cuentas abiertas esa columna sigue en 0.0
    # mientras se van agregando pedidos, así que acá se calcula al vuelo
    # para que el panel de "Cuentas Activas" muestre el total real.
    return [
        {
            "id": c.id,
            "mesa_id": c.mesa_id,
            "nombre_cliente": c.nombre_cliente,
            "total": c.total if c.estado == "cerrada" else calcular_total_cuenta(db, c.id),
            "estado": c.estado,
            "metodo_pago": c.metodo_pago,
            "created_at": c.created_at.isoformat(),
            "closed_at": c.closed_at.isoformat() if c.closed_at else None,
        }
        for c in cuentas
    ]


# ============================================================================
# POST /cuentas - Crear nueva cuenta
# ============================================================================


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nueva cuenta",
    description="Mesero abre nueva cuenta en una mesa",
)
async def crear_cuenta_endpoint(
    request: CuentaCreateRequest, db: Session = Depends(get_db)
):
    """
    POST /api/cuentas
    {
      "mesa_id": 5,
      "nombre_cliente": "Lucas"
    }

    Respuesta 201:
    {
      "id": 10,
      "mesa_id": 5,
      "nombre_cliente": "Lucas",
      "numero_secuencial": 5,
      "estado": "abierta",
      "total": 0.0,
      "created_at": "2025-01-08T14:30:00"
    }

    ERROR 400:
    {
      "detail": "Mesa 5 no existe"
    }
    """
    try:
        cuenta = crear_cuenta(
            db=db, mesa_id=request.mesa_id, nombre_cliente=request.nombre_cliente
        )

        if cuenta.mesa_id:
            actualizar_estado_mesa(db, cuenta.mesa_id)

        resultado = {
            "id": cuenta.id,
            "mesa_id": cuenta.mesa_id,
            "nombre_cliente": cuenta.nombre_cliente,
            "numero_secuencial": cuenta.numero_secuencial,
            "estado": cuenta.estado,
            "total": cuenta.total,
            "created_at": cuenta.created_at.isoformat(),
        }

        await manager.broadcast("cuenta_creada", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# GET /cuentas/{cuenta_id} - Obtener cuenta con pedidos
# ============================================================================


@router.get(
    "/{cuenta_id}",
    response_model=dict,
    summary="Obtener cuenta con pedidos",
    description="Retorna cuenta + todos sus pedidos",
)
def obtener_cuenta_endpoint(cuenta_id: int, db: Session = Depends(get_db)):
    """
    GET /api/cuentas/1

    Respuesta:
    {
      "cuenta": {
        "id": 1,
        "nombre_cliente": "Lucas",
        "mesa_id": 5,
        "estado": "abierta",
        "total": 19.00,
        "items_count": 2,
        "items_pendientes": 1
      },
      "pedidos": [
        {
          "id": 101,
          "producto": "Hamburguesa Clásica",
          "cantidad": 2,
          "precio_unitario": 8.00,
          "especificaciones": {"sin_cebolla": true},
          "estado": "entregado",
          "created_at": "2025-01-08T14:30:00"
        },
        {
          "id": 102,
          "producto": "Coca Cola 1L",
          "cantidad": 1,
          "precio_unitario": 3.00,
          "especificaciones": null,
          "estado": "en_proceso",
          "created_at": "2025-01-08T14:31:00"
        }
      ]
    }

    ERROR 404:
    {
      "detail": "Cuenta 1 no existe"
    }
    """
    cuenta_data = obtener_cuenta_con_pedidos(db, cuenta_id)

    if not cuenta_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cuenta {cuenta_id} no existe",
        )

    cuenta = cuenta_data["cuenta"]
    pedidos = cuenta_data["pedidos"]
    total = cuenta_data["total"]
    items_pendientes = cuenta_data["items_pendientes"]

    return {
        "cuenta": {
            "id": cuenta.id,
            "nombre_cliente": cuenta.nombre_cliente,
            "mesa_id": cuenta.mesa_id,
            "estado": cuenta.estado,
            "total": total,
            "items_count": len(pedidos),
            "items_pendientes": items_pendientes,
        },
        "pedidos": [
            {
                "id": p.id,
                "producto_id": p.producto_id,
                "producto": p.producto.nombre,
                "cantidad": p.cantidad,
                "precio_unitario": p.precio_unitario,
                "especificaciones": p.especificaciones,
                "estado": p.estado,
                "created_at": p.created_at.isoformat(),
                "editado_en": p.editado_en.isoformat() if p.editado_en else None,
            }
            for p in pedidos
        ],
    }


# ============================================================================
# PUT /cuentas/{cuenta_id} - Renombrar cuenta
# ============================================================================


@router.put(
    "/{cuenta_id}",
    response_model=dict,
    summary="Renombrar cuenta",
    description="Cambia el nombre_cliente de una cuenta existente",
)
def actualizar_cuenta_endpoint(
    cuenta_id: int, request: CuentaUpdateRequest, db: Session = Depends(get_db)
):
    """
    PUT /api/cuentas/1
    {"nombre_cliente": "Lucas Pérez"}

    ERROR 404:
    {
      "detail": "Cuenta 1 no existe"
    }
    """
    try:
        cuenta = actualizar_cuenta(
            db=db, cuenta_id=cuenta_id, nombre_cliente=request.nombre_cliente
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {
        "id": cuenta.id,
        "mesa_id": cuenta.mesa_id,
        "nombre_cliente": cuenta.nombre_cliente,
        "estado": cuenta.estado,
        "total": cuenta.total,
    }


# ============================================================================
# POST /cuentas/{cuenta_id}/cerrar - Cerrar cuenta (pagar)
# ============================================================================


@router.post(
    "/{cuenta_id}/cerrar",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Cerrar cuenta (cliente pagó)",
    description="Valida items entregados, calcula total, registra pago",
)
async def cerrar_cuenta_endpoint(
    cuenta_id: int, request: CuentaCerrarRequest, db: Session = Depends(get_db)
):
    """
    POST /api/cuentas/1/cerrar
    {
      "metodo_pago": "efectivo",
      "propina": 2.00
    }

    Respuesta 200:
    {
      "id": 1,
      "nombre_cliente": "Lucas",
      "mesa_id": 5,
      "estado": "cerrada",
      "total": 21.00,
      "propina": 2.00,
      "metodo_pago": "efectivo",
      "closed_at": "2025-01-08T14:40:00"
    }

    ERROR 400 - Items pendientes:
    {
      "detail": "Items pendientes: Coca Cola"
    }

    ERROR 404:
    {
      "detail": "Cuenta 1 no existe"
    }
    """
    cuenta = obtener_cuenta(db, cuenta_id)

    if not cuenta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cuenta {cuenta_id} no existe",
        )

    # Validar que puede cerrarse
    puede, error = puede_cerrar_cuenta(db, cuenta_id)

    if not puede:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    # Cerrar cuenta
    try:
        cuenta_cerrada = cerrar_cuenta(
            db=db,
            cuenta_id=cuenta_id,
            metodo_pago=request.metodo_pago,
            propina=request.propina,
        )

        # Actualizar estado de la mesa (pasa a disponible)
        if cuenta_cerrada.mesa_id:
            actualizar_estado_mesa(db, cuenta_cerrada.mesa_id)

        # Intentar imprimir comprobante
        imprimir_comprobante(cuenta_cerrada)

        resultado = {
            "id": cuenta_cerrada.id,
            "nombre_cliente": cuenta_cerrada.nombre_cliente,
            "mesa_id": cuenta_cerrada.mesa_id,
            "estado": cuenta_cerrada.estado,
            "total": cuenta_cerrada.total,
            "propina": cuenta_cerrada.propina,
            "metodo_pago": cuenta_cerrada.metodo_pago,
            "closed_at": cuenta_cerrada.closed_at.isoformat(),
        }

        await manager.broadcast("cuenta_cerrada", resultado)

        return resultado

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
