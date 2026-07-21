"""
app/services/cierre_caja_service.py

LÓGICA DE CAJA - Reporte de cierre simple
Agrega los totales de las cuentas cerradas desde el último cierre,
agrupados por método de pago. No maneja apertura de caja ni conteo
físico de efectivo (eso queda para una fase futura si se necesita).
"""

from sqlalchemy.orm import Session
from app.models import Cuenta, CierreCaja

METODOS_CONOCIDOS = {"efectivo", "tarjeta", "transferencia"}


def _fecha_ultimo_cierre(db: Session):
    ultimo = db.query(CierreCaja).order_by(CierreCaja.created_at.desc()).first()
    return ultimo.created_at if ultimo else None


def obtener_cuentas_pendientes(db: Session) -> list[Cuenta]:
    """
    Cuentas cerradas (pagadas) desde el último cierre de caja (o desde
    siempre, si nunca se ha cerrado caja).
    """
    query = db.query(Cuenta).filter(Cuenta.estado == "cerrada")

    desde = _fecha_ultimo_cierre(db)
    if desde:
        query = query.filter(Cuenta.closed_at > desde)

    return query.order_by(Cuenta.closed_at).all()


def calcular_totales_pendientes(db: Session) -> dict:
    """
    Suma las cuentas pendientes de cierre, agrupadas por método de pago.

    La propina se suma dentro del total de cada método (es plata real que
    entró por ese mismo canal — si pagó $10 + $2 de propina por tarjeta, el
    datáfono cobró $12) y además se reporta aparte en "propinas" para saber
    cuánto hay que repartirle al mesero.
    """
    cuentas = obtener_cuentas_pendientes(db)

    totales = {"efectivo": 0.0, "tarjeta": 0.0, "transferencia": 0.0, "otros": 0.0}
    propinas = 0.0

    for cuenta in cuentas:
        metodo = (cuenta.metodo_pago or "efectivo").lower()
        clave = metodo if metodo in METODOS_CONOCIDOS else "otros"
        totales[clave] += (cuenta.total or 0.0) + (cuenta.propina or 0.0)
        propinas += cuenta.propina or 0.0

    totales["propinas"] = propinas
    totales["total_recaudado"] = sum(
        v for k, v in totales.items() if k not in ("total_recaudado", "propinas")
    )
    totales["cuentas_incluidas"] = len(cuentas)

    return totales


def cerrar_caja(db: Session, cajero_usuario_id: int = None) -> CierreCaja:
    """
    Crea un nuevo cierre de caja con los totales pendientes.

    Raises:
      ValueError si no hay cuentas pendientes de incluir
    """
    totales = calcular_totales_pendientes(db)

    if totales["cuentas_incluidas"] == 0:
        raise ValueError("No hay cuentas nuevas para cerrar caja")

    cierre = CierreCaja(
        cajero_usuario_id=cajero_usuario_id,
        total_efectivo=totales["efectivo"],
        total_tarjeta=totales["tarjeta"],
        total_transferencia=totales["transferencia"],
        total_otros=totales["otros"],
        total_recaudado=totales["total_recaudado"],
        total_propinas=totales["propinas"],
        cuentas_incluidas=totales["cuentas_incluidas"],
    )

    db.add(cierre)
    db.commit()
    db.refresh(cierre)

    return cierre


def listar_cierres(db: Session) -> list[CierreCaja]:
    return db.query(CierreCaja).order_by(CierreCaja.created_at.desc()).all()
