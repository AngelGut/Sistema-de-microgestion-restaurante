"""
app/routers/caja.py

ENDPOINTS CAJA (reporte de cierre simple)
GET  /api/caja/pendiente  - totales de cuentas cerradas aún no incluidas en un cierre
POST /api/caja/cerrar     - crea el cierre de caja con esos totales
GET  /api/caja/historial  - lista cierres anteriores

Requiere estar autenticado (admin o cajero).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.models import Usuario
from app.services.cierre_caja_service import (
    calcular_totales_pendientes,
    cerrar_caja,
    listar_cierres,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/caja", tags=["caja"])


def _serializar_cierre(cierre) -> dict:
    return {
        "id": cierre.id,
        "cajero": cierre.cajero.nombre if cierre.cajero else None,
        "total_efectivo": cierre.total_efectivo,
        "total_tarjeta": cierre.total_tarjeta,
        "total_transferencia": cierre.total_transferencia,
        "total_otros": cierre.total_otros,
        "total_recaudado": cierre.total_recaudado,
        "total_propinas": cierre.total_propinas,
        "cuentas_incluidas": cierre.cuentas_incluidas,
        "created_at": cierre.created_at.isoformat(),
    }


@router.get(
    "/pendiente",
    response_model=dict,
    summary="Totales pendientes de cierre",
    description="Suma de cuentas cerradas desde el último cierre de caja",
)
def obtener_pendiente_endpoint(
    db: Session = Depends(get_db), _usuario: Usuario = Depends(get_current_user)
):
    return calcular_totales_pendientes(db)


@router.post(
    "/cerrar",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Cerrar caja del día",
    description="Registra el cierre con los totales pendientes",
)
def cerrar_caja_endpoint(
    db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)
):
    try:
        cierre = cerrar_caja(db, cajero_usuario_id=usuario.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return _serializar_cierre(cierre)


@router.get(
    "/historial",
    response_model=list[dict],
    summary="Historial de cierres de caja",
)
def listar_historial_endpoint(
    db: Session = Depends(get_db), _usuario: Usuario = Depends(get_current_user)
):
    return [_serializar_cierre(c) for c in listar_cierres(db)]
