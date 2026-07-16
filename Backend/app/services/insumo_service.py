"""
app/services/insumo_service.py

LÓGICA DE INVENTARIO
- Catálogo de unidades de medida
- Catálogo de insumos con stock manual (sin descuento automático)
"""

from sqlalchemy.orm import Session
from app.models import Insumo, UnidadMedida

# ============================================================================
# UNIDADES DE MEDIDA
# ============================================================================


def listar_unidades_medida(db: Session) -> list[UnidadMedida]:
    return db.query(UnidadMedida).order_by(UnidadMedida.nombre).all()


def crear_unidad_medida(db: Session, nombre: str, abreviatura: str) -> UnidadMedida:
    existente = db.query(UnidadMedida).filter(UnidadMedida.nombre == nombre).first()
    if existente:
        raise ValueError(f"Unidad '{nombre}' ya existe")

    unidad = UnidadMedida(nombre=nombre, abreviatura=abreviatura)
    db.add(unidad)
    db.commit()
    db.refresh(unidad)
    return unidad


# ============================================================================
# INSUMOS
# ============================================================================


def listar_insumos(db: Session, solo_activos: bool = False) -> list[Insumo]:
    query = db.query(Insumo)
    if solo_activos:
        query = query.filter(Insumo.activo == True)
    return query.order_by(Insumo.nombre).all()


def obtener_insumo(db: Session, insumo_id: int) -> Insumo | None:
    return db.query(Insumo).filter(Insumo.id == insumo_id).first()


def crear_insumo(
    db: Session,
    nombre: str,
    unidad_medida_id: int,
    tipo_insumo: str = None,
    stock_actual: float = 0.0,
    stock_minimo: float = 0.0,
) -> Insumo:
    unidad = db.query(UnidadMedida).filter(UnidadMedida.id == unidad_medida_id).first()
    if not unidad:
        raise ValueError(f"Unidad de medida {unidad_medida_id} no existe")

    insumo = Insumo(
        nombre=nombre,
        tipo_insumo=tipo_insumo,
        unidad_medida_id=unidad_medida_id,
        stock_actual=stock_actual,
        stock_minimo=stock_minimo,
        activo=True,
    )
    db.add(insumo)
    db.commit()
    db.refresh(insumo)
    return insumo


def actualizar_insumo(
    db: Session,
    insumo_id: int,
    nombre: str = None,
    tipo_insumo: str = None,
    unidad_medida_id: int = None,
    stock_actual: float = None,
    stock_minimo: float = None,
) -> Insumo:
    insumo = obtener_insumo(db, insumo_id)
    if not insumo:
        raise ValueError(f"Insumo {insumo_id} no existe")

    if nombre:
        insumo.nombre = nombre
    if tipo_insumo is not None:
        insumo.tipo_insumo = tipo_insumo
    if unidad_medida_id is not None:
        insumo.unidad_medida_id = unidad_medida_id
    if stock_actual is not None:
        insumo.stock_actual = stock_actual
    if stock_minimo is not None:
        insumo.stock_minimo = stock_minimo

    db.commit()
    db.refresh(insumo)
    return insumo


def cambiar_estado_insumo(db: Session, insumo_id: int, activo: bool) -> Insumo:
    insumo = obtener_insumo(db, insumo_id)
    if not insumo:
        raise ValueError(f"Insumo {insumo_id} no existe")

    insumo.activo = activo
    db.commit()
    db.refresh(insumo)
    return insumo


# ============================================================================
# SEED DATA
# ============================================================================

UNIDADES_SEED = [
    ("Gramos", "g"),
    ("Kilogramos", "kg"),
    ("Litros", "L"),
    ("Mililitros", "ml"),
    ("Unidad", "und"),
]

# (nombre, tipo_insumo, unidad, stock_actual, stock_minimo)
# Varios quedan con stock_actual < stock_minimo a propósito, para probar
# la alerta de "Stock bajo" desde el primer arranque.
INSUMOS_SEED = [
    ("Carne de res molida", "Proteína", "kg", 8.0, 10.0),
    ("Pechuga de pollo", "Proteína", "kg", 12.0, 8.0),
    ("Cerdo al pastor", "Proteína", "kg", 3.0, 5.0),
    ("Salchichas", "Proteína", "kg", 6.0, 4.0),
    ("Tocineta", "Proteína", "kg", 1.5, 3.0),
    ("Queso cheddar", "Lácteo", "kg", 4.0, 5.0),
    ("Queso de mano", "Lácteo", "kg", 6.0, 4.0),
    ("Queso vegano", "Lácteo", "kg", 0.5, 2.0),
    ("Lechuga", "Vegetal", "kg", 2.0, 3.0),
    ("Tomate", "Vegetal", "kg", 5.0, 3.0),
    ("Cebolla", "Vegetal", "kg", 4.0, 3.0),
    ("Aguacate", "Vegetal", "kg", 1.0, 2.5),
    ("Cilantro", "Vegetal", "kg", 0.8, 1.0),
    ("Repollo", "Vegetal", "kg", 3.0, 2.0),
    ("Masa de maíz (cachapa)", "Insumo Seco", "kg", 10.0, 6.0),
    ("Harina de trigo", "Insumo Seco", "kg", 15.0, 8.0),
    ("Pan brioche", "Insumo Seco", "und", 20.0, 15.0),
    ("Tortillas de maíz", "Insumo Seco", "und", 40.0, 20.0),
    ("Plátano verde", "Vegetal", "kg", 5.0, 4.0),
    ("Salsa rosada", "Salsa/Aderezo", "L", 2.0, 1.5),
    ("Salsa de ajo", "Salsa/Aderezo", "L", 0.5, 1.0),
    ("Salsa picante", "Salsa/Aderezo", "L", 1.5, 1.0),
    ("Coca Cola (botella 1L)", "Insumo Seco", "und", 24.0, 12.0),
    ("Jugo natural (litro)", "Insumo Seco", "L", 8.0, 6.0),
]


def crear_unidades_iniciales(db: Session) -> dict:
    """Crea el catálogo de unidades de medida si no existe. Retorna {nombre: UnidadMedida}."""
    existentes = db.query(UnidadMedida).count()
    if existentes > 0:
        print(f"⏭️  Unidades de medida ya existen ({existentes})")
        return {u.nombre: u for u in listar_unidades_medida(db)}

    print("🌱 Creando unidades de medida...")

    unidades_por_nombre = {}
    for nombre, abreviatura in UNIDADES_SEED:
        unidad = UnidadMedida(nombre=nombre, abreviatura=abreviatura)
        db.add(unidad)
        unidades_por_nombre[nombre] = unidad

    db.commit()
    print(f"✅ {len(UNIDADES_SEED)} unidades de medida creadas")

    return unidades_por_nombre


def crear_inventario_inicial(db: Session):
    """Crea el catálogo de insumos de demo (con stock variado) si no existe."""
    insumos_existentes = db.query(Insumo).count()
    if insumos_existentes > 0:
        print(f"⏭️  Inventario ya existe ({insumos_existentes} insumos)")
        return

    unidades_por_nombre = crear_unidades_iniciales(db)
    abreviatura_a_unidad = {u.abreviatura: u for u in unidades_por_nombre.values()}

    print("🌱 Creando inventario inicial...")

    for nombre, tipo_insumo, abreviatura, stock_actual, stock_minimo in INSUMOS_SEED:
        unidad = abreviatura_a_unidad.get(abreviatura)
        if not unidad:
            continue

        db.add(
            Insumo(
                nombre=nombre,
                tipo_insumo=tipo_insumo,
                unidad_medida_id=unidad.id,
                stock_actual=stock_actual,
                stock_minimo=stock_minimo,
                activo=True,
            )
        )

    db.commit()
    print(f"✅ {len(INSUMOS_SEED)} insumos creados")
