"""
app/routers/mesa.py

ENDPOINTS MESA
GET /api/mesas - listar todas
GET /api/mesas/{mesa_id} - obtener una
GET /api/mesas/{mesa_id}/cuentas - cuentas activas
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.mesa_service import (
    obtener_todas_mesas,
    obtener_mesa,
    obtener_estado_mesa,
    obtener_cuentas_activas_mesa,
    crear_mesas_iniciales,
)
from app.services.cuenta_service import calcular_total_cuenta
from app.models import Mesa, Cuenta

router = APIRouter(prefix="/mesas", tags=["mesas"])

# ============================================================================
# GET /mesas - Listar todas las mesas
# ============================================================================


@router.get(
    "",
    response_model=list[dict],
    summary="Listar todas las mesas",
    description="Retorna grid de mesas con estados actuales",
)
def listar_mesas(db: Session = Depends(get_db)):
    """
    GET /api/mesas

    Respuesta:
    [
      {
        "id": 1,
        "numero": 1,
        "capacidad": 4,
        "estado": "disponible",
        "cuentas_activas": 0
      },
      {
        "id": 2,
        "numero": 2,
        "capacidad": 4,
        "estado": "ocupada",
        "cuentas_activas": 2
      },
      ...
    ]
    """
    mesas = obtener_todas_mesas(db)

    resultado = []
    for mesa in mesas:
        estado = obtener_estado_mesa(db, mesa.id)
        cuentas_activas = (
            db.query(Cuenta)
            .filter(Cuenta.mesa_id == mesa.id, Cuenta.estado == "abierta")
            .count()
        )

        resultado.append(
            {
                "id": mesa.id,
                "numero": mesa.numero,
                "capacidad": mesa.capacidad,
                "estado": estado,
                "cuentas_activas": cuentas_activas,
            }
        )

    return resultado


# ============================================================================
# GET /mesas/{mesa_id} - Obtener una mesa específica
# ============================================================================


@router.get(
    "/{mesa_id}",
    response_model=dict,
    summary="Obtener mesa por ID",
    description="Retorna detalle de una mesa",
)
def obtener_mesa_endpoint(mesa_id: int, db: Session = Depends(get_db)):
    """
    GET /api/mesas/5

    Respuesta:
    {
      "id": 5,
      "numero": 5,
      "capacidad": 4,
      "estado": "ocupada",
      "cuentas_activas": 2,
      "cuentas": [
        {
          "id": 1,
          "nombre_cliente": "Lucas",
          "total": 45.00,
          "estado": "abierta"
        },
        ...
      ]
    }
    """
    mesa = obtener_mesa(db, mesa_id)

    if not mesa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Mesa {mesa_id} no existe"
        )

    estado = obtener_estado_mesa(db, mesa.id)
    cuentas = obtener_cuentas_activas_mesa(db, mesa.id)

    return {
        "id": mesa.id,
        "numero": mesa.numero,
        "capacidad": mesa.capacidad,
        "estado": estado,
        "cuentas_activas": len(cuentas),
        "cuentas": [
            # Estas son siempre cuentas abiertas (obtener_cuentas_activas_mesa),
            # y Cuenta.total solo se recalcula/persiste al cerrar — por eso se
            # calcula al vuelo acá, si no siempre saldría 0.0.
            {
                "id": c.id,
                "nombre_cliente": c.nombre_cliente,
                "total": calcular_total_cuenta(db, c.id),
                "items_count": len([p for p in c.pedidos if p.estado != "cancelado"]),
                "estado": c.estado,
            }
            for c in cuentas
        ],
    }


# ============================================================================
# GET /mesas/{mesa_id}/cuentas - Cuentas activas de una mesa
# ============================================================================


@router.get(
    "/{mesa_id}/cuentas",
    response_model=list[dict],
    summary="Obtener cuentas activas de una mesa",
    description="Retorna solo cuentas abiertas (abierta)",
)
def obtener_cuentas_mesa_endpoint(mesa_id: int, db: Session = Depends(get_db)):
    """
    GET /api/mesas/5/cuentas

    Respuesta:
    [
      {
        "id": 1,
        "nombre_cliente": "Lucas",
        "total": 45.00,
        "estado": "abierta",
        "items_count": 3
      },
      {
        "id": 2,
        "nombre_cliente": "Mario",
        "total": 67.00,
        "estado": "abierta",
        "items_count": 2
      }
    ]

    ERROR 404:
    {
      "detail": "Mesa 5 no existe"
    }
    """
    mesa = obtener_mesa(db, mesa_id)

    if not mesa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Mesa {mesa_id} no existe"
        )

    cuentas = obtener_cuentas_activas_mesa(db, mesa_id)

    resultado = []
    for cuenta in cuentas:
        items_count = db.query(Cuenta).filter(Cuenta.id == cuenta.id).first()
        items = len(items_count.pedidos) if items_count else 0

        resultado.append(
            {
                "id": cuenta.id,
                "nombre_cliente": cuenta.nombre_cliente,
                "total": calcular_total_cuenta(db, cuenta.id),
                "estado": cuenta.estado,
                "items_count": items,
            }
        )

    return resultado
