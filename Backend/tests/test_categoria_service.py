from app.services.producto_service import (
    crear_categoria,
    desactivar_categoria,
    obtener_todas_categorias,
)


def test_retirar_categoria_la_oculta_sin_borrar_productos(db_session, datos_semilla):
    categoria = datos_semilla["cat_comidas"]
    producto = datos_semilla["prod1"]

    desactivar_categoria(db_session, categoria.id)

    ids_visibles = {cat.id for cat in obtener_todas_categorias(db_session)}
    assert categoria.id not in ids_visibles
    assert producto.activo is True
    assert producto.categoria_id == categoria.id


def test_crear_categoria_reactiva_una_retirada_con_el_mismo_nombre(db_session, datos_semilla):
    categoria = datos_semilla["cat_comidas"]
    desactivar_categoria(db_session, categoria.id)

    reactivada = crear_categoria(db_session, "Comidas", orden=5)

    assert reactivada.id == categoria.id
    assert reactivada.activo is True
    assert reactivada.orden == 5
