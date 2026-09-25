"""
app/services/producto_service.py

LÓGICA DE PRODUCTOS
- Listar productos activos
- Filtrar por categoría
- Obtener ingredientes (especificaciones)
"""

from sqlalchemy.orm import Session
from app.models import Producto, Categoria, Ingrediente, Adicional

# ============================================================================
# PRODUCTOS
# ============================================================================


def obtener_todos_productos(db: Session, solo_activos: bool = True) -> list[Producto]:
    """
    Obtiene todos los productos.

    Args:
      solo_activos: si True, solo activos (soft delete)

    Returns:
      [Producto, ...]
    """
    query = db.query(Producto)

    if solo_activos:
        query = query.filter(Producto.activo == True)

    return query.order_by(Producto.nombre).all()


def obtener_producto(db: Session, producto_id: int) -> Producto | None:
    """
    Obtiene un producto específico (activo o inactivo).

    NOTA: no filtra por `activo` a propósito — se usa tanto para el detalle
    admin (editar, subir foto, agregar ingredientes/adicionales) como base
    de `activar_producto`/`desactivar_producto`, y todos esos casos deben
    poder encontrar productos inactivos. El listado público (menú del
    mesero) ya filtra activos por su cuenta en `obtener_todos_productos`.
    """
    return db.query(Producto).filter(Producto.id == producto_id).first()


def obtener_productos_por_categoria(db: Session, categoria_id: int) -> list[Producto]:
    """
    Obtiene productos de una categoría.

    Mesero ve menú:
    Categoría: Hamburguesas
    ├─ Hamburguesa Clásica - $8
    ├─ Hamburguesa Doble - $12
    └─ Hamburguesa Vegana - $10

    Args:
      categoria_id: ID de la categoría

    Returns:
      [Producto, ...]
    """
    return (
        db.query(Producto)
        .filter(Producto.categoria_id == categoria_id, Producto.activo == True)
        .order_by(Producto.nombre)
        .all()
    )


def buscar_productos(db: Session, busqueda: str) -> list[Producto]:
    """
    Busca productos por nombre (LIKE).

    Args:
      busqueda: texto a buscar

    Returns:
      [Producto, ...]
    """
    return (
        db.query(Producto)
        .filter(Producto.nombre.ilike(f"%{busqueda}%"), Producto.activo == True)
        .all()
    )


def crear_producto(
    db: Session, nombre: str, precio: float, categoria_id: int, descripcion: str = None
) -> Producto:
    """
    Crea nuevo producto.

    Args:
      nombre: nombre único
      precio: en dólares
      categoria_id: categoría
      descripcion: opcional

    Returns:
      Producto creado
    """
    producto = Producto(
        nombre=nombre,
        precio=precio,
        categoria_id=categoria_id,
        descripcion=descripcion,
        activo=True,
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    return producto


def actualizar_producto(
    db: Session,
    producto_id: int,
    nombre: str = None,
    precio: float = None,
    descripcion: str = None,
) -> Producto:
    """
    Actualiza un producto (admin).
    """
    producto = obtener_producto(db, producto_id)

    if not producto:
        raise ValueError("Producto no existe")

    if nombre:
        producto.nombre = nombre
    if precio:
        producto.precio = precio
    if descripcion is not None:
        producto.descripcion = descripcion

    db.commit()
    db.refresh(producto)

    return producto


def desactivar_producto(db: Session, producto_id: int) -> Producto:
    """
    Soft delete - marca como inactivo (no borra).

    Args:
      producto_id: ID del producto

    Returns:
      Producto desactivado
    """
    producto = obtener_producto(db, producto_id)

    if not producto:
        raise ValueError("Producto no existe")

    producto.activo = False
    db.commit()
    db.refresh(producto)

    return producto


def activar_producto(db: Session, producto_id: int) -> Producto:
    """
    Reactiva un producto previamente desactivado.

    Args:
      producto_id: ID del producto

    Returns:
      Producto activado
    """
    producto = obtener_producto(db, producto_id)

    if not producto:
        raise ValueError("Producto no existe")

    producto.activo = True
    db.commit()
    db.refresh(producto)

    return producto


# ============================================================================
# CATEGORÍAS
# ============================================================================


def obtener_todas_categorias(db: Session, solo_activas: bool = True) -> list[Categoria]:
    """
    Obtiene todas las categorías ordenadas.

    Returns:
      [Categoria, ...]
    """
    query = db.query(Categoria)
    if solo_activas:
        query = query.filter(Categoria.activo == True)
    return query.order_by(Categoria.orden, Categoria.nombre).all()


def obtener_categoria(db: Session, categoria_id: int) -> Categoria | None:
    """
    Obtiene una categoría específica.
    """
    return db.query(Categoria).filter(Categoria.id == categoria_id).first()


def crear_categoria(db: Session, nombre: str, orden: int = 0) -> Categoria:
    """
    Crea una categoría o vuelve a activar una que se había retirado del menú.
    """
    nombre_limpio = nombre.strip()
    existente = db.query(Categoria).filter(Categoria.nombre == nombre_limpio).first()
    if existente:
        if existente.activo:
            raise ValueError("Ya existe una categoría con ese nombre")
        existente.activo = True
        existente.orden = orden
        db.commit()
        db.refresh(existente)
        return existente

    categoria = Categoria(nombre=nombre_limpio, orden=orden)
    db.add(categoria)
    db.commit()
    db.refresh(categoria)

    return categoria


def desactivar_categoria(db: Session, categoria_id: int) -> Categoria:
    """Retira una categoría del menú preservando productos y ventas previas."""
    categoria = obtener_categoria(db, categoria_id)
    if not categoria:
        raise ValueError(f"Categoría {categoria_id} no existe")

    categoria.activo = False
    db.commit()
    db.refresh(categoria)
    return categoria


def actualizar_categoria(
    db: Session, categoria_id: int, nombre: str = None, orden: int = None
) -> Categoria:
    """
    Actualiza una categoría existente (admin).
    """
    categoria = obtener_categoria(db, categoria_id)

    if not categoria:
        raise ValueError(f"Categoría {categoria_id} no existe")

    if nombre:
        categoria.nombre = nombre
    if orden is not None:
        categoria.orden = orden

    db.commit()
    db.refresh(categoria)

    return categoria


# ============================================================================
# INGREDIENTES (Especificaciones)
# ============================================================================


def obtener_ingredientes_producto(db: Session, producto_id: int) -> list[Ingrediente]:
    """
    Obtiene especificaciones de un producto.

    Hamburguesa Clásica puede customizarse:
    ├─ Sin cebolla
    ├─ Sin tomate
    └─ Extra picante

    Args:
      producto_id: ID del producto

    Returns:
      [Ingrediente, ...]
    """
    return db.query(Ingrediente).filter(Ingrediente.producto_id == producto_id).all()


def agregar_ingrediente(db: Session, producto_id: int, nombre: str) -> Ingrediente:
    """
    Agrega ingrediente a producto.
    """
    producto = obtener_producto(db, producto_id)
    if not producto:
        raise ValueError(f"Producto {producto_id} no existe")

    ingrediente = Ingrediente(producto_id=producto_id, nombre=nombre)

    db.add(ingrediente)
    db.commit()
    db.refresh(ingrediente)

    return ingrediente


def eliminar_ingrediente(db: Session, ingrediente_id: int) -> None:
    """
    Elimina un ingrediente (admin).
    """
    ingrediente = db.query(Ingrediente).filter(Ingrediente.id == ingrediente_id).first()

    if not ingrediente:
        raise ValueError(f"Ingrediente {ingrediente_id} no existe")

    db.delete(ingrediente)
    db.commit()


def listar_catalogo_ingredientes(db: Session) -> list[str]:
    """
    Nombres ÚNICOS de ingredientes ya usados en cualquier producto.

    No es un catálogo aparte (no hay tabla nueva): se deriva de los
    Ingrediente existentes para poder sugerirlos al admin en vez de
    reescribirlos en cada producto (ej: "Sin cebolla" ya usado en 5
    hamburguesas distintas aparece una sola vez en esta lista).
    """
    filas = (
        db.query(Ingrediente.nombre)
        .distinct()
        .order_by(Ingrediente.nombre)
        .all()
    )
    return [f[0] for f in filas]


# ============================================================================
# ADICIONALES (Extras pagados)
# ============================================================================


def obtener_adicionales_producto(db: Session, producto_id: int) -> list[Adicional]:
    """
    Obtiene los extras pagados disponibles de un producto.

    Ej: Hamburguesa Clásica puede tener:
    ├─ Extra queso (+$2.50)
    └─ Tocineta (+$3.00)
    """
    return (
        db.query(Adicional)
        .filter(Adicional.producto_id == producto_id, Adicional.activo == True)
        .all()
    )


def agregar_adicional(
    db: Session, producto_id: int, nombre: str, precio_extra: float
) -> Adicional:
    """
    Agrega un adicional pagado a un producto (admin).
    """
    producto = obtener_producto(db, producto_id)
    if not producto:
        raise ValueError(f"Producto {producto_id} no existe")

    adicional = Adicional(
        producto_id=producto_id, nombre=nombre, precio_extra=precio_extra
    )

    db.add(adicional)
    db.commit()
    db.refresh(adicional)

    return adicional


def eliminar_adicional(db: Session, adicional_id: int) -> None:
    """
    Elimina un adicional (admin).
    """
    adicional = db.query(Adicional).filter(Adicional.id == adicional_id).first()

    if not adicional:
        raise ValueError(f"Adicional {adicional_id} no existe")

    db.delete(adicional)
    db.commit()


def listar_catalogo_adicionales(db: Session) -> list[dict]:
    """
    Nombres ÚNICOS de adicionales ya usados en cualquier producto, con el
    precio_extra más reciente como sugerencia (igual que los ingredientes,
    no es una tabla nueva: se deriva de los Adicional existentes).
    """
    filas = db.query(Adicional).order_by(Adicional.id.desc()).all()

    vistos = {}
    for a in filas:
        if a.nombre not in vistos:
            vistos[a.nombre] = a.precio_extra

    return [
        {"nombre": nombre, "precio_extra": precio}
        for nombre, precio in sorted(vistos.items())
    ]


def actualizar_imagen_producto(db: Session, producto_id: int, imagen_url: str) -> Producto:
    """
    Actualiza la foto de un producto (admin).
    """
    producto = obtener_producto(db, producto_id)
    if not producto:
        raise ValueError(f"Producto {producto_id} no existe")

    producto.imagen_url = imagen_url
    db.commit()
    db.refresh(producto)

    return producto


# ============================================================================
# SEED DATA
# ============================================================================


CATEGORIAS_SEED = [
    {"nombre": "Hamburguesas", "orden": 1},
    {"nombre": "Perros Calientes", "orden": 2},
    {"nombre": "Cachapas", "orden": 3},
    {"nombre": "Tacos", "orden": 4},
    {"nombre": "Entradas", "orden": 5},
    {"nombre": "Bebidas", "orden": 6},
    {"nombre": "Postres", "orden": 7},
]

# Ingredientes gratis (removibles) que se repiten mucho, por tipo de plato
ING_CARNES = ["Sin cebolla", "Sin tomate", "Sin lechuga", "Sin pepinillo", "Extra picante"]
ING_CACHAPA = ["Sin queso", "Extra dulce", "Extra picante"]
ING_TACO = ["Sin cebolla", "Sin cilantro", "Extra picante", "Sin limón"]

# Adicionales pagados que se repiten mucho, por tipo de plato
AD_CARNES = [("Extra queso", 2.00), ("Tocineta", 3.00), ("Aguacate", 1.50)]
AD_CACHAPA = [("Extra queso", 2.00), ("Jamón", 2.50)]

PRODUCTOS_SEED = [
    # (categoria, nombre, precio, descripcion, ingredientes, adicionales)
    (
        "Hamburguesas",
        "Hamburguesa Clásica",
        8.00,
        "Pan brioche, carne de res, queso cheddar, lechuga, tomate y salsa especial.",
        ING_CARNES,
        AD_CARNES,
    ),
    (
        "Hamburguesas",
        "Hamburguesa Doble",
        12.00,
        "Dos carnes de res, doble queso cheddar y todo lo demás.",
        ING_CARNES,
        AD_CARNES,
    ),
    (
        "Hamburguesas",
        "Hamburguesa Vegana",
        9.50,
        "Base de garbanzos y vegetales, lechuga, tomate y salsa vegana.",
        ["Sin cebolla", "Sin tomate", "Sin lechuga"],
        [("Aguacate", 1.50), ("Queso vegano", 2.50)],
    ),
    (
        "Perros Calientes",
        "Perro Clásico",
        6.00,
        "Salchicha, papitas, salsas y repollo.",
        ["Sin repollo", "Sin cebolla", "Extra picante"],
        [("Extra queso", 2.00), ("Tocineta", 3.00)],
    ),
    (
        "Perros Calientes",
        "Perro Especial",
        8.00,
        "Salchicha, queso derretido, tocineta y papitas.",
        ["Sin repollo", "Sin cebolla", "Extra picante"],
        [("Extra queso", 2.00), ("Extra tocineta", 3.00)],
    ),
    (
        "Cachapas",
        "Cachapa con Queso",
        7.00,
        "Cachapa de maíz dulce rellena de queso de mano.",
        ING_CACHAPA,
        AD_CACHAPA,
    ),
    (
        "Cachapas",
        "Cachapa con Queso y Jamón",
        8.50,
        "Cachapa de maíz dulce rellena de queso de mano y jamón.",
        ING_CACHAPA,
        AD_CACHAPA,
    ),
    (
        "Tacos",
        "Taco Pastor",
        5.00,
        "Tortilla de maíz, cerdo al pastor, piña y cilantro.",
        ING_TACO,
        [("Extra queso", 1.50), ("Guacamole", 2.00)],
    ),
    (
        "Tacos",
        "Taco de Carne",
        5.50,
        "Tortilla de maíz, carne de res desmechada y pico de gallo.",
        ING_TACO,
        [("Extra queso", 1.50), ("Guacamole", 2.00)],
    ),
    (
        "Entradas",
        "Tequeños (Ración)",
        5.00,
        "8 tequeños de queso, crujientes por fuera.",
        ["Sin salsa"],
        [("Salsa de ajo extra", 1.00), ("Salsa rosada extra", 1.00)],
    ),
    (
        "Entradas",
        "Patacón con Queso",
        6.00,
        "Plátano verde frito, relleno de queso derretido.",
        ["Sin queso"],
        [("Carne mechada", 3.00), ("Pollo desmechado", 2.50)],
    ),
    (
        "Bebidas",
        "Coca Cola 1L",
        3.00,
        None,
        [],
        [],
    ),
    (
        "Bebidas",
        "Jugo Natural",
        2.50,
        "Parchita, naranja o piña (a elegir).",
        [],
        [],
    ),
    (
        "Bebidas",
        "Malta",
        2.00,
        None,
        [],
        [],
    ),
    (
        "Bebidas",
        "Agua Mineral",
        1.50,
        None,
        [],
        [],
    ),
    (
        "Postres",
        "Torta de Chocolate",
        4.00,
        "Porción de torta húmeda de chocolate.",
        [],
        [("Helado de vainilla", 1.50)],
    ),
    (
        "Postres",
        "Quesillo",
        3.50,
        "Flan venezolano tradicional.",
        [],
        [],
    ),
]


def crear_menu_inicial(db: Session):
    """
    Crea un menú de demo amplio (categorías, productos, ingredientes y
    adicionales) para poder probar la app con datos realistas.
    """
    categorias_existentes = db.query(Categoria).count()
    if categorias_existentes > 0:
        print(f"⏭️  Menú ya existe ({categorias_existentes} categorías)")
        return

    print("🌱 Creando menú inicial...")

    categorias_por_nombre = {}
    for cat_data in CATEGORIAS_SEED:
        cat = Categoria(**cat_data)
        db.add(cat)
        categorias_por_nombre[cat_data["nombre"]] = cat

    db.commit()

    for nombre_cat, nombre_prod, precio, descripcion, ingredientes, adicionales in PRODUCTOS_SEED:
        producto = Producto(
            nombre=nombre_prod,
            precio=precio,
            categoria_id=categorias_por_nombre[nombre_cat].id,
            descripcion=descripcion,
            activo=True,
        )
        db.add(producto)
        db.commit()
        db.refresh(producto)

        for nombre_ing in ingredientes:
            db.add(Ingrediente(producto_id=producto.id, nombre=nombre_ing))

        for nombre_ad, precio_extra in adicionales:
            db.add(Adicional(producto_id=producto.id, nombre=nombre_ad, precio_extra=precio_extra))

        db.commit()

    print(f"✅ Menú inicial creado ({len(PRODUCTOS_SEED)} productos)")
