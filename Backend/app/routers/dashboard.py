"""
app/routers/dashboard.py

ENDPOINTS DASHBOARD (Admin)
GET /api/dashboard/resumen?periodo=hoy|semana|mes - resumen del período
GET /api/dashboard/top-productos - top 10 productos (hoy)
GET /api/dashboard/cancelaciones - pedidos cancelados hoy
GET /api/dashboard/tendencia-ventas - ventas de los últimos 7 días (gráfico)
GET /api/dashboard/actividad-reciente - mesas con cuentas abiertas
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.models import Usuario
from app.services.reporte_service import (
    obtener_resumen,
    top_productos_periodo,
    rango_fechas,
    obtener_pedidos_cancelados_hoy,
    obtener_monto_cancelado_hoy,
    obtener_tendencia_ventas,
    obtener_actividad_reciente,
)
from app.utils.security import require_admin_o_cajero

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

# ============================================================================
# GET /dashboard/resumen?periodo=hoy|semana|mes - Resumen del período
# ============================================================================


@router.get(
    "/resumen",
    response_model=dict,
    summary="Resumen del período (dashboard principal)",
    description="Métricas principales para admin. periodo: hoy | semana | mes",
)
def obtener_resumen_endpoint(
    periodo: str = "hoy",
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_admin_o_cajero),
):
    """
    GET /api/dashboard/resumen?periodo=hoy

    Respuesta:
    {
      "ventas_totales": 2450.00,
      "delta_ventas_pct": 12.4,
      "transacciones": 12,
      "ticket_promedio": 204.17,
      "top_productos": [...],
      "tiempo_promedio_cocina": 14.5,
      "tiempo_maximo_cocina": 32.0,
      "cancelaciones_cantidad": 2,
      "cancelaciones_monto": 16.00,
      "pedidos_activos": {"en_cocina": 8, "en_mesa": 16, "total": 24}
    }
    """
    if periodo not in ("hoy", "semana", "mes"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="periodo debe ser 'hoy', 'semana' o 'mes'",
        )

    resumen = obtener_resumen(db, periodo)

    return {
        "ventas_totales": round(resumen["ventas_totales"], 2),
        "delta_ventas_pct": round(resumen["delta_ventas_pct"], 1),
        "transacciones": resumen["transacciones"],
        "ticket_promedio": round(resumen["ticket_promedio"], 2),
        "top_productos": resumen["top_productos"],
        "tiempo_promedio_cocina": round(resumen["tiempo_promedio_cocina"], 1),
        "tiempo_maximo_cocina": round(resumen["tiempo_maximo_cocina"], 1),
        "cancelaciones_cantidad": resumen["cancelaciones_cantidad"],
        "cancelaciones_monto": round(resumen["cancelaciones_monto"], 2),
        "pedidos_activos": resumen["pedidos_activos"],
    }


# ============================================================================
# GET /dashboard/top-productos - Top 10 productos vendidos hoy
# ============================================================================


@router.get(
    "/top-productos",
    response_model=list[dict],
    summary="Top productos más vendidos",
    description="Ranking de productos por cantidad vendida hoy",
)
def obtener_top_productos(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_admin_o_cajero),
):
    """
    GET /api/dashboard/top-productos
    """
    inicio, fin = rango_fechas("hoy")
    return top_productos_periodo(db, inicio, fin, limite=10)


# ============================================================================
# GET /dashboard/cancelaciones - Auditoría de cancelaciones (hoy)
# ============================================================================


@router.get(
    "/cancelaciones",
    response_model=dict,
    summary="Pedidos cancelados hoy",
    description="Auditoría: motivos de cancelación, quién, cuándo",
)
def obtener_cancelaciones(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_admin_o_cajero),
):
    """
    GET /api/dashboard/cancelaciones
    """
    cancelaciones = obtener_pedidos_cancelados_hoy(db)
    monto_total = obtener_monto_cancelado_hoy(db)

    return {
        "total_cancelaciones": len(cancelaciones),
        "monto_total_cancelado": round(monto_total, 2),
        "items": cancelaciones,
    }


# ============================================================================
# GET /dashboard/tendencia-ventas - Ventas de los últimos 7 días
# ============================================================================


@router.get(
    "/tendencia-ventas",
    response_model=list[dict],
    summary="Tendencia de ventas (últimos 7 días)",
    description="Para el gráfico de barras del dashboard",
)
def obtener_tendencia_ventas_endpoint(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_admin_o_cajero),
):
    """
    GET /api/dashboard/tendencia-ventas

    Respuesta:
    [{"dia": "Lun", "fecha": "2025-01-06", "ventas": 450.0}, ...]
    """
    return obtener_tendencia_ventas(db)


# ============================================================================
# GET /dashboard/actividad-reciente - Mesas con cuentas abiertas
# ============================================================================


@router.get(
    "/actividad-reciente",
    response_model=list[dict],
    summary="Actividad reciente de mesas",
    description="Cuentas abiertas con pedidos, para la tabla del dashboard",
)
def obtener_actividad_reciente_endpoint(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_admin_o_cajero),
):
    """
    GET /api/dashboard/actividad-reciente

    Respuesta:
    [
      {
        "cuenta_id": 1,
        "mesa": 12,
        "cliente": "Lucas",
        "tiempo_minutos": 45,
        "total": 85.50,
        "estado": "Pendiente"
      },
      ...
    ]
    """
    return obtener_actividad_reciente(db, limite=10)
