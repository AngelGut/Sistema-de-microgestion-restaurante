"""
app/services/seed_service.py

Orquesta datos de demo TRANSACCIONALES (cuentas + pedidos en distintos
estados, ventas ya cerradas, una cancelación) para que la app tenga
actividad real desde el primer arranque: mesas ocupadas, tickets en
cocina, ventas en el dashboard, etc.

Solo corre si no hay ninguna cuenta todavía (una sola vez, sobre una
base de datos nueva).
"""

from sqlalchemy.orm import Session
from app.models import Cuenta, Producto
from app.services.mesa_service import obtener_mesa_por_numero
from app.services.cuenta_service import crear_cuenta, cerrar_cuenta
from app.services.pedido_service import crear_pedido, cambiar_estado_pedido, cancelar_pedido


def _id_producto(db: Session, nombre: str) -> int | None:
    producto = db.query(Producto).filter(Producto.nombre == nombre).first()
    return producto.id if producto else None


def _crear_cuenta_en_mesa(db: Session, numero_mesa: int, nombre_cliente: str) -> Cuenta:
    mesa = obtener_mesa_por_numero(db, numero_mesa)
    return crear_cuenta(db, mesa_id=mesa.id, nombre_cliente=nombre_cliente)


def _pedido(db: Session, cuenta_id: int, nombre_producto: str, cantidad: int, especificaciones=None):
    producto_id = _id_producto(db, nombre_producto)
    if not producto_id:
        return None
    return crear_pedido(
        db, cuenta_id=cuenta_id, producto_id=producto_id, cantidad=cantidad,
        especificaciones=especificaciones,
    )


def crear_actividad_demo(db: Session):
    """Crea mesas activas con pedidos en distintos estados + ventas cerradas + 1 cancelación."""
    if db.query(Cuenta).count() > 0:
        print(f"⏭️  Actividad demo ya existe ({db.query(Cuenta).count()} cuentas)")
        return

    print("🌱 Creando actividad demo (mesas activas, cocina, ventas)...")

    # Mesa 3: pedido recién llegado a cocina (estado "espera")
    c1 = _crear_cuenta_en_mesa(db, 3, "Lucas")
    _pedido(db, c1.id, "Hamburguesa Clásica", 2, {"Sin cebolla": True})
    _pedido(db, c1.id, "Coca Cola 1L", 2)

    # Mesa 5: un pedido en preparación, otro ya entregado
    c2 = _crear_cuenta_en_mesa(db, 5, "María")
    p2a = _pedido(db, c2.id, "Cachapa con Queso", 1)
    if p2a:
        cambiar_estado_pedido(db, pedido_id=p2a.id, nuevo_estado="en_proceso")
    p2b = _pedido(db, c2.id, "Jugo Natural", 1)
    if p2b:
        cambiar_estado_pedido(db, pedido_id=p2b.id, nuevo_estado="en_proceso")
        cambiar_estado_pedido(db, pedido_id=p2b.id, nuevo_estado="entregado")

    # Mesa 8: todo entregado, lista para pagar
    c3 = _crear_cuenta_en_mesa(db, 8, "Carlos")
    for nombre, cantidad in [("Taco Pastor", 3), ("Malta", 2)]:
        p = _pedido(db, c3.id, nombre, cantidad)
        if p:
            cambiar_estado_pedido(db, pedido_id=p.id, nuevo_estado="en_proceso")
            cambiar_estado_pedido(db, pedido_id=p.id, nuevo_estado="entregado")

    # Mesa 2: un pedido cancelado (para probar auditoría) + uno entregado
    c4 = _crear_cuenta_en_mesa(db, 2, "Andrea")
    p4a = _pedido(db, c4.id, "Perro Especial", 1)
    if p4a:
        cancelar_pedido(db, pedido_id=p4a.id, motivo="Cliente cambió de pedido", usuario_id=1)
    p4b = _pedido(db, c4.id, "Tequeños (Ración)", 1)
    if p4b:
        cambiar_estado_pedido(db, pedido_id=p4b.id, nuevo_estado="en_proceso")
        cambiar_estado_pedido(db, pedido_id=p4b.id, nuevo_estado="entregado")

    # Ventas ya cerradas (para Dashboard, Tendencia de Ventas e Historial)
    ventas_cerradas = [
        (1, "Pedro", [("Hamburguesa Doble", 1), ("Coca Cola 1L", 1)]),
        (4, "Sofía", [("Cachapa con Queso y Jamón", 1), ("Jugo Natural", 1)]),
        (6, "Miguel", [("Taco de Carne", 2), ("Agua Mineral", 1)]),
    ]
    metodos_pago = ["efectivo", "tarjeta", "transferencia"]

    for i, (numero_mesa, cliente, items) in enumerate(ventas_cerradas):
        cuenta = _crear_cuenta_en_mesa(db, numero_mesa, cliente)
        for nombre, cantidad in items:
            p = _pedido(db, cuenta.id, nombre, cantidad)
            if p:
                cambiar_estado_pedido(db, pedido_id=p.id, nuevo_estado="en_proceso")
                cambiar_estado_pedido(db, pedido_id=p.id, nuevo_estado="entregado")
        cerrar_cuenta(
            db, cuenta_id=cuenta.id, metodo_pago=metodos_pago[i % len(metodos_pago)], propina=2.0
        )

    print("✅ Actividad demo creada (4 mesas activas, 3 ventas cerradas, 1 cancelación)")
