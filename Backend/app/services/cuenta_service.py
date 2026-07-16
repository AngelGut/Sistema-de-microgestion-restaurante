"""
app/services/cuenta_service.py

LÓGICA DE CUENTAS
Una Cuenta = factura de una mesa

Ejemplo:
  Mesa 5 tiene 3 cuentas abiertas:
  - Cuenta 1: Lucas (abierta) - pedidos de Lucas
  - Cuenta 2: Mario (abierta) - pedidos de Mario
  - Cuenta 3: María (abierta) - pedidos de María

Flujo:
1. Mesero abre nueva cuenta en mesa
2. Mesero agrega pedidos a cuenta
3. Cocinero ve pedidos, prepara
4. Mesero entrega, cliente come
5. Mesero CIERRA cuenta (pagó)
6. Mesa vuelve a disponible

Responsabilidades:
1. Crear cuenta
2. Obtener cuenta + sus pedidos
3. Calcular total (suma de pedidos)
4. Validar que pueda cerrarse (todos entregados)
5. Cerrar cuenta (guardar en historial)
"""

from sqlalchemy.orm import Session
from app.models import Cuenta, Pedido, Producto
from datetime import datetime

# ============================================================================
# CREAR CUENTA
# ============================================================================


def crear_cuenta(db: Session, mesa_id: int, nombre_cliente: str) -> Cuenta:
    """
    Crea NUEVA CUENTA en una mesa.

    Cuando mesero presiona "Nueva Cuenta" en Mesa 5:

    LÓGICA:
    - Generar número secuencial para el recibo
    - Crear cuenta con estado='abierta'
    - Total comienza en $0 (se calcula cuando cierra)

    Args:
      mesa_id: ID de la mesa donde se abre
      nombre_cliente: nombre de quién ordena (Lucas, María, etc)

    Returns:
      Cuenta creada
    """
    # Calcular número secuencial
    # En un día: recibos 001, 002, 003, etc.
    ultima_cuenta = db.query(Cuenta).order_by(Cuenta.numero_secuencial.desc()).first()

    numero_secuencial = (ultima_cuenta.numero_secuencial + 1) if ultima_cuenta else 1

    # Crear cuenta
    cuenta = Cuenta(
        mesa_id=mesa_id,
        numero_secuencial=numero_secuencial,
        nombre_cliente=nombre_cliente,
        estado="abierta",
        total=0.0,
    )

    db.add(cuenta)
    db.commit()
    db.refresh(cuenta)

    return cuenta


# ============================================================================
# OBTENER CUENTAS
# ============================================================================


def obtener_cuenta(db: Session, cuenta_id: int) -> Cuenta | None:
    """
    Obtiene una cuenta específica.

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      Cuenta si existe, None si no
    """
    return db.query(Cuenta).filter(Cuenta.id == cuenta_id).first()


def listar_cuentas_por_estado(db: Session, estado: str = "abierta") -> list[Cuenta]:
    """
    Lista TODAS las cuentas en cierto estado, de cualquier mesa.

    Uso: panel de "Cuentas Activas" del mesero (todas las mesas a la vez).

    Args:
      estado: "abierta", "cerrada"

    Returns:
      [Cuenta, ...] ordenadas por más antigua primero
    """
    return (
        db.query(Cuenta)
        .filter(Cuenta.estado == estado)
        .order_by(Cuenta.created_at)
        .all()
    )


def actualizar_cuenta(db: Session, cuenta_id: int, nombre_cliente: str) -> Cuenta:
    """
    Renombra el nombre_cliente de una cuenta existente.
    """
    cuenta = obtener_cuenta(db, cuenta_id)

    if not cuenta:
        raise ValueError(f"Cuenta {cuenta_id} no existe")

    cuenta.nombre_cliente = nombre_cliente
    db.commit()
    db.refresh(cuenta)

    return cuenta


def obtener_cuenta_con_pedidos(db: Session, cuenta_id: int) -> dict:
    """
    Obtiene cuenta + TODOS sus pedidos.

    ESTO ES LO QUE MESERO VE en pantalla:

    Cuenta 1 - Lucas
    - Hamburguesa x2 (sin cebolla) - $16
    - Coca Cola x1 - $3
    Total: $19

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      {
        "cuenta": Cuenta,
        "pedidos": [Pedido, Pedido, ...],
        "total": 19.0,
        "items_pendientes": 1  # cuántos no están entregados
      }
    """
    cuenta = obtener_cuenta(db, cuenta_id)

    if not cuenta:
        return None

    # Obtener todos los pedidos de la cuenta
    pedidos = db.query(Pedido).filter(Pedido.cuenta_id == cuenta_id).all()

    # Calcular total
    total = sum(
        p.precio_unitario * p.cantidad for p in pedidos if p.estado != "cancelado"
    )

    # Contar items pendientes (no entregados)
    items_pendientes = sum(
        1 for p in pedidos if p.estado not in ["entregado", "cancelado"]
    )

    return {
        "cuenta": cuenta,
        "pedidos": pedidos,
        "total": total,
        "items_pendientes": items_pendientes,
    }


# ============================================================================
# CALCULAR TOTAL
# ============================================================================


def calcular_total_cuenta(db: Session, cuenta_id: int) -> float:
    """
    Calcula TOTAL de una cuenta.

    IMPORTANTE:
    - Suma SOLO pedidos no cancelados
    - Usa precio_unitario guardado en pedido (snapshot)
    - No calcula dinámicamente desde productos

    POR QUÉ guardar precio_unitario?
    Si mañana cambias precio de hamburguesa de $8 a $10,
    las cuentas viejas deben seguir con $8.

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      float: total en dólares
    """
    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.cuenta_id == cuenta_id,
            Pedido.estado != "cancelado",  # Ignorar cancelados
        )
        .all()
    )

    total = sum(p.precio_unitario * p.cantidad for p in pedidos)

    return total


def contar_items_pendientes(db: Session, cuenta_id: int) -> int:
    """
    Cuenta items que AÚN NO están entregados.

    Estados que CUENTAN como pendientes:
    - "espera" (recién creado)
    - "en_proceso" (cocinero está preparando)

    Estados que NO cuentan:
    - "entregado" ✅
    - "cancelado" (no cuenta porque se perdió)

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      int: cantidad de items pendientes
    """
    return (
        db.query(Pedido)
        .filter(
            Pedido.cuenta_id == cuenta_id,
            Pedido.estado.in_(["espera", "en_proceso"]),  # Pendientes
        )
        .count()
    )


# ============================================================================
# VALIDAR CIERRE DE CUENTA
# ============================================================================


def puede_cerrar_cuenta(db: Session, cuenta_id: int) -> tuple[bool, str | None]:
    """
    Valida si una cuenta puede cerrarse.

    REGLA CRÍTICA:
    NO se puede cerrar si hay items pendientes.

    Ejemplo:
      Cuenta tiene:
      - Hamburguesa: entregado ✅
      - Coca Cola: en_proceso ❌
      → NO puede cerrar
      → Mesero ve error: "Espera a que cocina termine Coca Cola"

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      (bool, error_message)
      - (True, None) si puede cerrar
      - (False, "motivo") si NO puede
    """
    cuenta = obtener_cuenta(db, cuenta_id)

    if not cuenta:
        return False, "Cuenta no existe"

    if cuenta.estado != "abierta":
        return False, f"Cuenta ya está {cuenta.estado}"

    # Contar items pendientes
    pendientes = contar_items_pendientes(db, cuenta_id)

    if pendientes > 0:
        # Obtener detalles de qué falta
        pedidos_pendientes = (
            db.query(Pedido)
            .filter(
                Pedido.cuenta_id == cuenta_id,
                Pedido.estado.in_(["espera", "en_proceso"]),
            )
            .all()
        )

        items = ", ".join([f"{p.producto.nombre}" for p in pedidos_pendientes])

        return False, f"Items pendientes: {items}"

    # ✅ Puede cerrarse
    return True, None


# ============================================================================
# CERRAR CUENTA (PAGAR)
# ============================================================================


def cerrar_cuenta(
    db: Session, cuenta_id: int, metodo_pago: str = "efectivo", propina: float = 0.0
) -> Cuenta:
    """
    CIERRA una cuenta (cliente pagó).

    PASOS:
    1. Validar que todos items están entregados
    2. Calcular total
    3. Guardar método de pago + propina
    4. Marcar como cerrada
    5. Registrar hora de cierre

    IMPORTANTE:
    Después de cerrar, la mesa pasa a "disponible" automático
    (manejado en mesa_service.actualizar_estado_mesa)

    Args:
      cuenta_id: ID de la cuenta
      metodo_pago: "efectivo", "tarjeta", "transferencia"
      propina: monto de propina

    Returns:
      Cuenta cerrada

    Raises:
      ValueError si no puede cerrarse
    """
    # Validar
    puede_cerrar, error = puede_cerrar_cuenta(db, cuenta_id)

    if not puede_cerrar:
        raise ValueError(error)

    cuenta = obtener_cuenta(db, cuenta_id)

    # Calcular total
    total = calcular_total_cuenta(db, cuenta_id)

    # Actualizar cuenta
    cuenta.estado = "cerrada"
    cuenta.total = total
    cuenta.metodo_pago = metodo_pago
    cuenta.propina = propina
    cuenta.closed_at = datetime.utcnow()

    db.commit()
    db.refresh(cuenta)

    return cuenta
