"""
app/services/reporte_service.py

LÓGICA DE REPORTES
- Ventas por período (hoy / semana / mes)
- Top productos
- Tiempo promedio cocina
- Auditoría de cancelaciones
- Tendencia de ventas (últimos 7 días)
- Actividad reciente de mesas
- Conteo de pedidos activos
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Cuenta, Pedido, Producto, Mesa
from datetime import datetime, timedelta

DIAS_SEMANA_ES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

# ============================================================================
# RANGO DE FECHAS
# ============================================================================


def rango_fechas(periodo: str) -> tuple[datetime, datetime]:
    """
    Traduce "hoy" | "semana" | "mes" a un rango [inicio, fin] de datetime.

    - hoy: desde las 00:00 de hoy
    - semana: últimos 7 días (incluye hoy)
    - mes: últimos 30 días (incluye hoy)
    """
    hoy = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    fin = hoy + timedelta(days=1) - timedelta(microseconds=1)

    if periodo == "semana":
        inicio = hoy - timedelta(days=6)
    elif periodo == "mes":
        inicio = hoy - timedelta(days=29)
    else:
        inicio = hoy

    return inicio, fin


# ============================================================================
# VENTAS
# ============================================================================


def obtener_ventas_periodo(db: Session, inicio: datetime, fin: datetime) -> float:
    """Suma de cuentas cerradas dentro del rango [inicio, fin]."""
    resultado = (
        db.query(func.sum(Cuenta.total))
        .filter(
            Cuenta.estado == "cerrada",
            Cuenta.closed_at >= inicio,
            Cuenta.closed_at <= fin,
        )
        .scalar()
    )

    return float(resultado) if resultado else 0.0


def contar_transacciones_periodo(db: Session, inicio: datetime, fin: datetime) -> int:
    """Cantidad de cuentas cerradas dentro del rango."""
    return (
        db.query(func.count(Cuenta.id))
        .filter(
            Cuenta.estado == "cerrada",
            Cuenta.closed_at >= inicio,
            Cuenta.closed_at <= fin,
        )
        .scalar()
        or 0
    )


def ticket_promedio_periodo(db: Session, inicio: datetime, fin: datetime) -> float:
    """Ticket promedio (venta total / cantidad transacciones) del rango."""
    venta_total = obtener_ventas_periodo(db, inicio, fin)
    transacciones = contar_transacciones_periodo(db, inicio, fin)

    if transacciones == 0:
        return 0.0

    return venta_total / transacciones


def calcular_delta_ventas(db: Session, periodo: str) -> float:
    """
    % de cambio de ventas vs el período equivalente inmediatamente anterior.

    Ej: "hoy" compara contra ayer; "semana" compara contra los 7 días previos.
    """
    inicio, fin = rango_fechas(periodo)
    duracion = fin - inicio

    inicio_anterior = inicio - duracion - timedelta(microseconds=1)
    fin_anterior = inicio - timedelta(microseconds=1)

    ventas_actual = obtener_ventas_periodo(db, inicio, fin)
    ventas_anterior = obtener_ventas_periodo(db, inicio_anterior, fin_anterior)

    if ventas_anterior == 0:
        return 0.0

    return ((ventas_actual - ventas_anterior) / ventas_anterior) * 100


# ============================================================================
# PRODUCTOS
# ============================================================================


def top_productos_periodo(
    db: Session, inicio: datetime, fin: datetime, limite: int = 10
) -> list[dict]:
    """
    Top N productos más vendidos en el rango [inicio, fin].

    Returns:
      [{"producto": ..., "cantidad": ..., "ingresos": ..., "precio_unitario": ...}, ...]
    """
    resultados = (
        db.query(
            Producto.nombre,
            func.sum(Pedido.cantidad).label("cantidad_total"),
            func.sum(Pedido.precio_unitario * Pedido.cantidad).label("ingresos_total"),
            Producto.precio,
        )
        .join(Pedido, Producto.id == Pedido.producto_id)
        .filter(
            Pedido.estado != "cancelado",
            Pedido.created_at >= inicio,
            Pedido.created_at <= fin,
        )
        .group_by(Producto.id, Producto.nombre, Producto.precio)
        .order_by(func.sum(Pedido.cantidad).desc())
        .limit(limite)
        .all()
    )

    return [
        {
            "producto": r[0],
            "cantidad": r[1] or 0,
            "ingresos": float(r[2]) if r[2] else 0.0,
            "precio_unitario": r[3],
        }
        for r in resultados
    ]


# ============================================================================
# COCINA - TIEMPO
# ============================================================================


def _tiempos_cocina_periodo(db: Session, inicio: datetime, fin: datetime) -> list[float]:
    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.estado == "entregado",
            Pedido.delivered_at.isnot(None),
            Pedido.created_at >= inicio,
            Pedido.created_at <= fin,
        )
        .all()
    )

    return [(p.delivered_at - p.created_at).total_seconds() / 60 for p in pedidos]


def obtener_tiempo_promedio_cocina_periodo(
    db: Session, inicio: datetime, fin: datetime
) -> float:
    """Tiempo PROMEDIO desde "espera" → "entregado" en el rango."""
    tiempos = _tiempos_cocina_periodo(db, inicio, fin)
    return sum(tiempos) / len(tiempos) if tiempos else 0.0


def obtener_tiempo_maximo_cocina_periodo(
    db: Session, inicio: datetime, fin: datetime
) -> float:
    """Tiempo MÁXIMO de un pedido (el más lento) en el rango."""
    tiempos = _tiempos_cocina_periodo(db, inicio, fin)
    return max(tiempos) if tiempos else 0.0


# ============================================================================
# AUDITORÍA - CANCELACIONES
# ============================================================================


def obtener_pedidos_cancelados_periodo(
    db: Session, inicio: datetime, fin: datetime
) -> list[dict]:
    """AUDITORÍA: pedidos cancelados en el rango [inicio, fin]."""
    cancelados = (
        db.query(Pedido)
        .filter(
            Pedido.estado == "cancelado",
            Pedido.created_at >= inicio,
            Pedido.created_at <= fin,
        )
        .all()
    )

    resultado = []
    for ped in cancelados:
        resultado.append(
            {
                "pedido_id": ped.id,
                "producto": ped.producto.nombre,
                "cantidad": ped.cantidad,
                "monto": ped.precio_unitario * ped.cantidad,
                "motivo": ped.cancelado_por_motivo,
                "cancelado_por": f"usuario_{ped.cancelado_por_usuario_id}",
                "hora": ped.created_at.strftime("%H:%M"),
            }
        )

    return resultado


def obtener_monto_cancelado_periodo(db: Session, inicio: datetime, fin: datetime) -> float:
    """Monto TOTAL cancelado en el rango."""
    resultado = (
        db.query(func.sum(Pedido.precio_unitario * Pedido.cantidad))
        .filter(
            Pedido.estado == "cancelado",
            Pedido.created_at >= inicio,
            Pedido.created_at <= fin,
        )
        .scalar()
    )

    return float(resultado) if resultado else 0.0


# Compatibilidad: helpers "hoy" usados fuera del dashboard (ej. auditoría de ventas)
def obtener_pedidos_cancelados_hoy(db: Session) -> list[dict]:
    inicio, fin = rango_fechas("hoy")
    return obtener_pedidos_cancelados_periodo(db, inicio, fin)


def obtener_monto_cancelado_hoy(db: Session) -> float:
    inicio, fin = rango_fechas("hoy")
    return obtener_monto_cancelado_periodo(db, inicio, fin)


# ============================================================================
# PEDIDOS ACTIVOS (en cocina vs en mesa)
# ============================================================================


def contar_pedidos_activos(db: Session) -> dict:
    """
    Pedidos activos AHORA MISMO (sin importar fecha):
    - en_cocina: espera + en_proceso
    - en_mesa: entregado pero la cuenta sigue abierta (aún no se pagó)
    """
    en_cocina = (
        db.query(func.count(Pedido.id))
        .filter(Pedido.estado.in_(["espera", "en_proceso"]))
        .scalar()
        or 0
    )

    en_mesa = (
        db.query(func.count(Pedido.id))
        .join(Cuenta, Pedido.cuenta_id == Cuenta.id)
        .filter(Pedido.estado == "entregado", Cuenta.estado == "abierta")
        .scalar()
        or 0
    )

    return {"en_cocina": en_cocina, "en_mesa": en_mesa, "total": en_cocina + en_mesa}


# ============================================================================
# TENDENCIA DE VENTAS (últimos 7 días)
# ============================================================================


def obtener_tendencia_ventas(db: Session) -> list[dict]:
    """
    Ventas por día de los últimos 7 días (incluye hoy), para el gráfico de barras.

    Returns:
      [{"dia": "Lun", "fecha": "2025-01-06", "ventas": 450.0}, ...]
    """
    hoy = datetime.utcnow().date()
    resultado = []

    for i in range(6, -1, -1):
        fecha = hoy - timedelta(days=i)
        inicio = datetime.combine(fecha, datetime.min.time())
        fin = inicio + timedelta(days=1) - timedelta(microseconds=1)

        ventas = obtener_ventas_periodo(db, inicio, fin)

        resultado.append(
            {
                "dia": DIAS_SEMANA_ES[fecha.weekday()],
                "fecha": fecha.isoformat(),
                "ventas": round(ventas, 2),
            }
        )

    return resultado


# ============================================================================
# ACTIVIDAD RECIENTE (mesas con cuentas abiertas)
# ============================================================================


def obtener_actividad_reciente(db: Session, limite: int = 10) -> list[dict]:
    """
    Cuentas abiertas con al menos un pedido, para la tabla "Actividad Reciente".

    El estado mostrado es el más "urgente" de sus pedidos:
    Pendiente (hay algo en espera) > Proceso (hay algo en preparación) > Entregado.
    """
    cuentas = (
        db.query(Cuenta)
        .filter(Cuenta.estado == "abierta")
        .order_by(Cuenta.created_at.desc())
        .limit(limite * 2)  # de sobra, filtramos las sin pedidos abajo
        .all()
    )

    resultado = []
    for cuenta in cuentas:
        pedidos = [p for p in cuenta.pedidos if p.estado != "cancelado"]
        if not pedidos:
            continue

        estados = {p.estado for p in pedidos}
        if "espera" in estados:
            estado_label = "Pendiente"
        elif "en_proceso" in estados:
            estado_label = "Proceso"
        else:
            estado_label = "Entregado"

        total = sum(p.precio_unitario * p.cantidad for p in pedidos)
        tiempo_minutos = (datetime.utcnow() - cuenta.created_at).total_seconds() / 60

        resultado.append(
            {
                "cuenta_id": cuenta.id,
                "mesa": cuenta.mesa.numero if cuenta.mesa else None,
                "cliente": cuenta.nombre_cliente,
                "tiempo_minutos": round(tiempo_minutos, 0),
                "total": round(total, 2),
                "estado": estado_label,
            }
        )

        if len(resultado) >= limite:
            break

    return resultado


# ============================================================================
# RESUMEN GENERAL
# ============================================================================


def obtener_resumen(db: Session, periodo: str = "hoy") -> dict:
    """
    DASHBOARD - Resumen completo del período ("hoy" | "semana" | "mes").
    """
    inicio, fin = rango_fechas(periodo)

    return {
        "ventas_totales": obtener_ventas_periodo(db, inicio, fin),
        "delta_ventas_pct": calcular_delta_ventas(db, periodo),
        "transacciones": contar_transacciones_periodo(db, inicio, fin),
        "ticket_promedio": ticket_promedio_periodo(db, inicio, fin),
        "top_productos": top_productos_periodo(db, inicio, fin, limite=5),
        "tiempo_promedio_cocina": obtener_tiempo_promedio_cocina_periodo(db, inicio, fin),
        "tiempo_maximo_cocina": obtener_tiempo_maximo_cocina_periodo(db, inicio, fin),
        "cancelaciones_cantidad": len(
            obtener_pedidos_cancelados_periodo(db, inicio, fin)
        ),
        "cancelaciones_monto": obtener_monto_cancelado_periodo(db, inicio, fin),
        "pedidos_activos": contar_pedidos_activos(db),
    }
