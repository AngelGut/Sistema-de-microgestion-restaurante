"""
app/services/mesa_service.py

LÓGICA DE MESAS
- Mesas son físicas (1-20)
- Estados: disponible, ocupada, mantenimiento
- Una mesa ocupada = tiene cuentas activas

Responsabilidades:
1. Obtener todas las mesas
2. Obtener estado de una mesa
3. Marcar ocupada/disponible según cuentas
4. Cambiar a mantenimiento
"""

from sqlalchemy.orm import Session
from app.models import Mesa, Cuenta

# ============================================================================
# OBTENER MESAS
# ============================================================================


def obtener_todas_mesas(db: Session) -> list[Mesa]:
    """
    Retorna TODAS las mesas ordenadas por número.

    Uso: GET /mesas → lista de mesas para que mesero seleccione

    Returns:
      [Mesa(id=1, numero=1, estado='disponible', capacidad=4),
       Mesa(id=2, numero=2, estado='ocupada', capacidad=4),
       ...]
    """
    return db.query(Mesa).order_by(Mesa.numero).all()


def obtener_mesa(db: Session, mesa_id: int) -> Mesa | None:
    """
    Obtiene una mesa específica por ID.

    Args:
      mesa_id: ID de la mesa (PK)

    Returns:
      Mesa si existe, None si no
    """
    return db.query(Mesa).filter(Mesa.id == mesa_id).first()


def obtener_mesa_por_numero(db: Session, numero: int) -> Mesa | None:
    """
    Obtiene mesa por su número (1-20).

    Menos común que por ID, pero útil para UI.

    Args:
      numero: número de la mesa (1-20)

    Returns:
      Mesa si existe, None si no
    """
    return db.query(Mesa).filter(Mesa.numero == numero).first()


# ============================================================================
# ESTADO DE MESAS
# ============================================================================


def obtener_estado_mesa(db: Session, mesa_id: int) -> str:
    """
    Obtiene el estado ACTUAL de una mesa.

    Estados:
    - disponible: sin cuentas activas
    - ocupada: tiene cuentas con estado='abierta'
    - mantenimiento: admin la marcó como NO disponible

    LÓGICA IMPORTANTE:
    El estado no se guarda en tabla Mesa.estado siempre.
    Se CALCULA según cuentas activas.

    Ejemplo:
      Mesa 5 estaba "ocupada"
      Última cuenta se cerró (pagó)
      → Mesa pasa a "disponible" automático

    Args:
      mesa_id: ID de la mesa

    Returns:
      string: "disponible", "ocupada", "mantenimiento"
    """
    mesa = obtener_mesa(db, mesa_id)

    if not mesa:
        return None

    # Si está en mantenimiento, retorna eso
    if mesa.estado == "mantenimiento":
        return "mantenimiento"

    # Si NO está en mantenimiento, calcula según cuentas activas
    cuentas_activas = (
        db.query(Cuenta)
        .filter(
            Cuenta.mesa_id == mesa_id,
            Cuenta.estado == "abierta",  # Solo cuentas abiertas
        )
        .count()
    )

    # Si hay cuentas abiertas → ocupada
    # Si no hay → disponible
    return "ocupada" if cuentas_activas > 0 else "disponible"


def contar_cuentas_activas(db: Session, mesa_id: int) -> int:
    """
    Cuenta cuántas cuentas activas tiene una mesa.

    Uso: saber si mesa está libre o no

    Args:
      mesa_id: ID de la mesa

    Returns:
      int: cantidad de cuentas con estado='abierta'
    """
    return (
        db.query(Cuenta)
        .filter(Cuenta.mesa_id == mesa_id, Cuenta.estado == "abierta")
        .count()
    )


def obtener_cuentas_mesa(db: Session, mesa_id: int) -> list[Cuenta]:
    """
    Obtiene TODAS las cuentas (abiertas + cerradas) de una mesa.

    Uso: historial de mesa

    Args:
      mesa_id: ID de la mesa

    Returns:
      [Cuenta(id=1, nombre='Lucas', total=45, estado='cerrada'),
       Cuenta(id=2, nombre='Mario', total=67, estado='abierta'),
       ...]
    """
    return (
        db.query(Cuenta)
        .filter(Cuenta.mesa_id == mesa_id)
        .order_by(Cuenta.created_at.desc())
        .all()
    )


def obtener_cuentas_activas_mesa(db: Session, mesa_id: int) -> list[Cuenta]:
    """
    Obtiene SOLO las cuentas activas de una mesa.

    ESTO ES LO QUE MESERO VE:
    Mesa 5:
    - Cuenta 1: Lucas (abierta) - $45
    - Cuenta 2: Mario (abierta) - $67

    Uso: GET /mesas/{id}/cuentas → mesero elige cuál editar

    Args:
      mesa_id: ID de la mesa

    Returns:
      [Cuenta(estado='abierta'), ...]
    """
    return (
        db.query(Cuenta)
        .filter(Cuenta.mesa_id == mesa_id, Cuenta.estado == "abierta")
        .all()
    )


# ============================================================================
# ACTUALIZAR ESTADO MESA
# ============================================================================


def marcar_mesa_mantenimiento(db: Session, mesa_id: int):
    """
    Admin marca mesa como "mantenimiento" (no disponible).

    Uso: mesa rota, hay que arreglarla

    Args:
      mesa_id: ID de la mesa a marcar
    """
    mesa = obtener_mesa(db, mesa_id)
    if mesa:
        mesa.estado = "mantenimiento"
        db.commit()


def restaurar_mesa_disponible(db: Session, mesa_id: int):
    """
    Admin restaura mesa a "disponible" después de mantenimiento.

    Args:
      mesa_id: ID de la mesa
    """
    mesa = obtener_mesa(db, mesa_id)
    if mesa:
        mesa.estado = "disponible"
        db.commit()


def actualizar_estado_mesa(db: Session, mesa_id: int):
    """
    AUTOMÁTICO - Actualiza estado de mesa según cuentas activas.

    Llamar DESPUÉS de cerrar una cuenta:

    Ejemplo:
      cuenta.estado = "cerrada"
      db.commit()
      actualizar_estado_mesa(db, mesa_id)
      # Mesa pasa a "disponible" automático

    Args:
      mesa_id: ID de la mesa
    """
    mesa = obtener_mesa(db, mesa_id)
    if not mesa or mesa.estado == "mantenimiento":
        return

    # Contar cuentas activas
    cuentas_activas = contar_cuentas_activas(db, mesa_id)

    # Actualizar estado
    mesa.estado = "ocupada" if cuentas_activas > 0 else "disponible"
    db.commit()


# ============================================================================
# CREAR MESAS (SEED)
# ============================================================================


def crear_mesas_iniciales(db: Session):
    """
    Crea las 20 mesas del restaurante.

    Llamar UNA SOLA VEZ en startup si no existen.

    Capacidades por mesa:
    - Mesas 1-6: 4 personas (mesas pequeñas)
    - Mesas 7-15: 6 personas (mesas medianas)
    - Mesas 16-20: 8 personas (mesas grandes)
    """
    # Verificar que no existen
    mesas_existentes = db.query(Mesa).count()
    if mesas_existentes > 0:
        print(f"⏭️  Mesas ya existen ({mesas_existentes} mesas)")
        return

    print("🌱 Creando 20 mesas...")

    for numero in range(1, 21):
        # Capacidad según número
        if numero <= 6:
            capacidad = 4
        elif numero <= 15:
            capacidad = 6
        else:
            capacidad = 8

        mesa = Mesa(numero=numero, capacidad=capacidad, estado="disponible")
        db.add(mesa)

    db.commit()
    print("✅ 20 mesas creadas")
