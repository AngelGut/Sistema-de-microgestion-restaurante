"""
app/services/pedido_service.py

LÓGICA DE PEDIDOS
Un Pedido = item individual dentro de una cuenta

Ejemplo:
  Cuenta 1 - Lucas
  ├─ Pedido 1: Hamburguesa x2 (sin cebolla) - estado: espera
  ├─ Pedido 2: Coca Cola x1 - estado: en_proceso
  └─ Pedido 3: Papa frita x2 - estado: entregado

Flujo:
1. Mesero crea pedido (especificaciones: sin cebolla, etc)
2. Cocina recibe en tiempo real (WebSocket)
3. Cocinero marca "En Proceso"
4. Cocinero marca "Entregado"
5. Mesero ve estado actualizado
6. Si mesero cancela: requiere MOTIVO (auditoría)

Estados:
- espera: recién creado, pendiente cocina
- en_proceso: cocinero está preparando
- entregado: listo, se llevó a la mesa
- cancelado: anulado (guarda motivo)

Responsabilidades:
1. Crear pedido
2. Cambiar estado
3. Cancelar pedido (con motivo)
4. Obtener pedidos por estado
"""

from sqlalchemy.orm import Session
from app.models import Pedido, Cuenta, Producto, Usuario, Adicional
from datetime import datetime

# ============================================================================
# CREAR PEDIDO
# ============================================================================


def crear_pedido(
    db: Session,
    cuenta_id: int,
    producto_id: int,
    cantidad: int,
    especificaciones: dict = None,
    adicionales_ids: list[int] = None,
) -> Pedido:
    """
    Crea NUEVO PEDIDO en una cuenta.

    Cuando mesero agrega "Hamburguesa x2 (sin cebolla)" al carrito
    y presiona "Enviar Pedido":

    LÓGICA:
    1. Validar que cuenta existe y está abierta
    2. Validar que producto existe
    3. GUARDAR SNAPSHOT del precio (importante para auditoría)
    4. Guardar especificaciones (JSON)
    5. Crear pedido con estado='espera'

    POR QUÉ guardar snapshot del precio?
    Si hoy Hamburguesa cuesta $8 y la persona ordena,
    mañana cambias a $10, esa persona sigue pagando $8.

    Args:
      cuenta_id: ID de la cuenta
      producto_id: ID del producto
      cantidad: cuántas unidades
      especificaciones: dict {sin_cebolla: true, sin_tomate: true}

    Returns:
      Pedido creado

    Raises:
      ValueError si cuenta o producto no existe
    """
    # Validar cuenta
    cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id).first()
    if not cuenta:
        raise ValueError(f"Cuenta {cuenta_id} no existe")

    if cuenta.estado != "abierta":
        raise ValueError(f"Cuenta no está abierta (estado: {cuenta.estado})")

    # Validar producto
    producto = db.query(Producto).filter(Producto.id == producto_id).first()
    if not producto:
        raise ValueError(f"Producto {producto_id} no existe")

    if not producto.activo:
        raise ValueError(f"Producto '{producto.nombre}' no disponible")

    # Validar cantidad
    if cantidad <= 0:
        raise ValueError("Cantidad debe ser > 0")

    # Validar y sumar adicionales pagados (ej: "Extra queso +$2.50")
    precio_unitario = producto.precio
    especificaciones = dict(especificaciones) if especificaciones else {}

    if adicionales_ids:
        adicionales = (
            db.query(Adicional)
            .filter(Adicional.id.in_(adicionales_ids), Adicional.producto_id == producto_id)
            .all()
        )
        if len(adicionales) != len(set(adicionales_ids)):
            raise ValueError("Uno o más adicionales no son válidos para este producto")

        precio_unitario += sum(a.precio_extra for a in adicionales)
        especificaciones["_adicionales"] = [
            f"{a.nombre} (+${a.precio_extra:.2f})" for a in adicionales
        ]

    # Crear pedido con snapshot del precio
    pedido = Pedido(
        cuenta_id=cuenta_id,
        producto_id=producto_id,
        cantidad=cantidad,
        precio_unitario=precio_unitario,  # ← SNAPSHOT (nunca cambia, incluye adicionales)
        especificaciones=especificaciones or None,
        estado="espera",
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    return pedido


# ============================================================================
# EDITAR PEDIDO
# ============================================================================


def editar_pedido(
    db: Session,
    pedido_id: int,
    cantidad: int,
    especificaciones: dict = None,
    adicionales_ids: list[int] = None,
) -> Pedido:
    """
    Corrige un pedido que ya se envió a cocina (alguien se equivocó al
    tomarlo: cantidad, ingredientes o adicionales).

    Reemplaza cantidad/especificaciones/adicionales por completo (mismo
    contrato que crear_pedido, no un parche parcial) y marca `editado_en`
    para que cocina vea la alerta en el ticket.

    Solo se puede editar mientras no se haya entregado ni cancelado —
    después de eso ya se sirvió, no tiene sentido "corregir".

    Args:
      pedido_id: ID del pedido
      cantidad: nueva cantidad
      especificaciones: dict {sin_cebolla: true, ...} (reemplaza el anterior)
      adicionales_ids: IDs de adicionales pagados (reemplaza los anteriores)

    Returns:
      Pedido editado

    Raises:
      ValueError si el pedido no existe, ya no es editable, o los datos son inválidos
    """
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise ValueError(f"Pedido {pedido_id} no existe")

    if pedido.estado not in ("espera", "en_proceso"):
        raise ValueError(
            f"No se puede editar un pedido en estado '{pedido.estado}'"
        )

    if cantidad <= 0:
        raise ValueError("Cantidad debe ser > 0")

    precio_unitario = pedido.producto.precio
    especificaciones = dict(especificaciones) if especificaciones else {}

    if adicionales_ids:
        adicionales = (
            db.query(Adicional)
            .filter(
                Adicional.id.in_(adicionales_ids),
                Adicional.producto_id == pedido.producto_id,
            )
            .all()
        )
        if len(adicionales) != len(set(adicionales_ids)):
            raise ValueError("Uno o más adicionales no son válidos para este producto")

        precio_unitario += sum(a.precio_extra for a in adicionales)
        especificaciones["_adicionales"] = [
            f"{a.nombre} (+${a.precio_extra:.2f})" for a in adicionales
        ]

    pedido.cantidad = cantidad
    pedido.especificaciones = especificaciones or None
    pedido.precio_unitario = precio_unitario
    pedido.editado_en = datetime.utcnow()

    db.commit()
    db.refresh(pedido)

    return pedido


# ============================================================================
# OBTENER PEDIDOS
# ============================================================================


def obtener_pedido(db: Session, pedido_id: int) -> Pedido | None:
    """
    Obtiene un pedido específico.

    Args:
      pedido_id: ID del pedido

    Returns:
      Pedido si existe, None si no
    """
    return db.query(Pedido).filter(Pedido.id == pedido_id).first()


def obtener_pedidos_cuenta(db: Session, cuenta_id: int) -> list[Pedido]:
    """
    Obtiene TODOS los pedidos de una cuenta.

    ESTO VE EL MESERO:
    Cuenta 1 - Lucas
    ├─ Hamburguesa x2 - $16 (estado: entregado) ✅
    ├─ Coca Cola x1 - $3 (estado: en_proceso) ⏳
    └─ Papa frita x2 - $6 (estado: cancelado) ❌

    Args:
      cuenta_id: ID de la cuenta

    Returns:
      [Pedido, Pedido, ...]
    """
    return (
        db.query(Pedido)
        .filter(Pedido.cuenta_id == cuenta_id)
        .order_by(Pedido.created_at)
        .all()
    )


def obtener_pedidos_por_estado(db: Session, estado: str | list[str]) -> list[Pedido]:
    """
    Obtiene TODOS los pedidos en cierto estado (o varios).

    ESTO VE LA COCINA:
    Cuando cocinero abre app, ve todos los pedidos "espera":
    - Hamburguesa x2 (Mesa 5, Lucas)
    - Papa frita x3 (Mesa 3, María)
    - etc.

    Args:
      estado: "espera", "en_proceso", "entregado", "cancelado", o una lista de esos valores

    Returns:
      [Pedido, Pedido, ...]
    """
    estados = estado if isinstance(estado, list) else [estado]

    return (
        db.query(Pedido)
        .filter(Pedido.estado.in_(estados))
        .order_by(Pedido.created_at)
        .all()
    )


def obtener_pedidos_mesa(db: Session, mesa_id: int, estado: str = None) -> list[Pedido]:
    """
    Obtiene pedidos de TODOS en una mesa (sin importar cuenta).

    Útil para cocina saber: "¿qué está pendiente en Mesa 5?"

    Args:
      mesa_id: ID de la mesa
      estado: filtrar por estado (optional)

    Returns:
      [Pedido, Pedido, ...]
    """
    query = db.query(Pedido).join(Cuenta).filter(Cuenta.mesa_id == mesa_id)

    if estado:
        query = query.filter(Pedido.estado == estado)

    return query.order_by(Pedido.created_at).all()


# ============================================================================
# CAMBIAR ESTADO (Cocinero → En Proceso → Entregado)
# ============================================================================


def cambiar_estado_pedido(db: Session, pedido_id: int, nuevo_estado: str) -> Pedido:
    """
    Cocinero cambia estado de un pedido.

    ESTADOS VÁLIDOS:
    espera → en_proceso → entregado → (fin)

    VALIDACIONES:
    1. No se puede saltar estados (espera → entregado directo = NO)
    2. No se puede retroceder (entregado → en_proceso = NO)
    3. Cancelado no cambia (auditoría)

    Args:
      pedido_id: ID del pedido
      nuevo_estado: "espera", "en_proceso", "entregado"

    Returns:
      Pedido actualizado

    Raises:
      ValueError si transición es inválida
    """
    pedido = obtener_pedido(db, pedido_id)

    if not pedido:
        raise ValueError(f"Pedido {pedido_id} no existe")

    # Estados válidos
    estados_validos = ["espera", "en_proceso", "entregado", "cancelado", "devuelto"]

    if nuevo_estado not in estados_validos:
        raise ValueError(f"Estado '{nuevo_estado}' no válido")

    # No se puede cambiar pedidos cancelados
    if pedido.estado == "cancelado":
        raise ValueError("No se puede cambiar estado de pedido cancelado")

    # Validar transiciones válidas
    transiciones_validas = {
        "espera": ["en_proceso", "entregado", "cancelado"],
        "en_proceso": ["entregado", "cancelado"],
        "entregado": ["en_proceso", "devuelto", "cancelado"],
        "devuelto": ["en_proceso", "entregado", "cancelado"],
    }

    if nuevo_estado not in transiciones_validas.get(pedido.estado, []):
        raise ValueError(f"No se puede cambiar de '{pedido.estado}' a '{nuevo_estado}'")

    # Cambiar estado
    pedido.estado = nuevo_estado

    # Si es "entregado", guardar hora
    if nuevo_estado == "entregado":
        pedido.delivered_at = datetime.utcnow()

    db.commit()
    db.refresh(pedido)

    return pedido


# ============================================================================
# DEVOLVER PEDIDO (Reclamo de cliente -> Cocina con alta prioridad)
# ============================================================================


def devolver_pedido(db: Session, pedido_id: int, motivo: str) -> Pedido:
    """
    Mesero devuelve un pedido entregado debido a error/reclamo.
    Vuelve a cocina en estado 'devuelto' con máxima prioridad.
    """
    pedido = obtener_pedido(db, pedido_id)
    if not pedido:
        raise ValueError(f"Pedido {pedido_id} no existe")

    if pedido.estado != "entregado":
        raise ValueError(f"Solo se puede devolver un pedido entregado (estado actual: '{pedido.estado}')")

    if not motivo or len(motivo.strip()) < 5:
        raise ValueError("El motivo de devolución debe tener al menos 5 caracteres")

    especs = dict(pedido.especificaciones) if pedido.especificaciones else {}
    especs["_motivo_devolucion"] = motivo.strip()

    pedido.especificaciones = especs
    pedido.estado = "devuelto"
    pedido.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(pedido)
    return pedido


# ============================================================================
# CANCELAR PEDIDO (con motivo)
# ============================================================================


def cancelar_pedido(
    db: Session, pedido_id: int, motivo: str, usuario_id: int = None
) -> Pedido:
    """
    Mesero CANCELA un pedido.

    IMPORTANTE:
    - Requiere MOTIVO (auditoría)
    - Guarda quién canceló
    - Solo se puede si está "espera" o "en_proceso"

    Ejemplo:
      Mesero: "Cliente cambió de idea"
      → pedido.cancelado_por_motivo = "Cliente cambió de idea"
      → pedido.cancelado_por_usuario_id = 1 (mesero1)
      → pedido.estado = "cancelado"
      → En reportes: auditoría completa

    Args:
      pedido_id: ID del pedido
      motivo: razón de cancelación (auditoría)
      usuario_id: ID del mesero que cancela

    Returns:
      Pedido cancelado

    Raises:
      ValueError si no puede cancelarse
    """
    pedido = obtener_pedido(db, pedido_id)

    if not pedido:
        raise ValueError(f"Pedido {pedido_id} no existe")

    # Validaciones
    if not motivo or len(motivo.strip()) < 5:
        raise ValueError("Motivo debe tener mínimo 5 caracteres")

    if pedido.estado not in ["espera", "en_proceso", "entregado", "devuelto"]:
        raise ValueError(f"No se puede cancelar pedido en estado '{pedido.estado}'")

    # Cancelar
    pedido.estado = "cancelado"
    pedido.cancelado_por_motivo = motivo
    if usuario_id:
        pedido.cancelado_por_usuario_id = usuario_id

    db.commit()
    db.refresh(pedido)

    return pedido


# ============================================================================
# AUDITORÍA Y REPORTES
# ============================================================================


def obtener_pedidos_cancelados(db: Session, dias: int = 1) -> list[dict]:
    """
    Auditoría: obtiene pedidos cancelados en últimos N días.

    ADMIN usa esto para ver por qué se pierden ventas.

    Returns:
      [
        {
          "pedido_id": 1,
          "producto": "Hamburguesa",
          "cantidad": 2,
          "precio": 16,
          "motivo": "Cliente cambió de idea",
          "cancelado_por": "mesero1",
          "fecha": "2025-01-08 14:30"
        },
        ...
      ]
    """
    # TODO: implementar query con filtro de fecha
    pass


def obtener_tiempo_promedio_cocina(db: Session) -> float:
    """
    Reportes: tiempo promedio desde "espera" a "entregado".

    ADMIN usa para saber si cocina es eficiente.

    Returns:
      float: minutos promedio
    """
    # TODO: implementar con cálculo de tiempos
    pass
