import pytest
from app.services.pedido_service import (
    crear_pedido,
    cambiar_estado_pedido,
    cancelar_pedido,
    editar_pedido,
    obtener_pedido,
    obtener_pedidos_cuenta,
    obtener_pedidos_por_estado,
)
from app.services.cuenta_service import crear_cuenta

def test_crear_pedido_exitoso(db_session, datos_semilla):
    """Verifica que un pedido se crea correctamente con su snapshot de precio y estado inicial."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    adic = datos_semilla["adic1"]

    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Juan Pérez")

    # Crear pedido con un adicional
    pedido = crear_pedido(
        db=db_session,
        cuenta_id=cuenta.id,
        producto_id=prod.id,
        cantidad=2,
        especificaciones={"sin_cebolla": True},
        adicionales_ids=[adic.id]
    )

    assert pedido.id is not None
    assert pedido.cuenta_id == cuenta.id
    assert pedido.cantidad == 2
    assert pedido.estado == "espera"
    # Precio snapshot: $10.0 + $2.5 = $12.50
    assert pedido.precio_unitario == 12.50
    assert pedido.especificaciones["sin_cebolla"] is True
    assert "_adicionales" in pedido.especificaciones

def test_crear_pedido_validaciones(db_session, datos_semilla):
    """Valida rechazos: cuenta inexistente, producto inactivo, cantidad <= 0."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    prod_inactivo = datos_semilla["prod_inactivo"]

    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Ana Gómez")

    # Cantidad <= 0
    with pytest.raises(ValueError, match="Cantidad debe ser > 0"):
        crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=0)

    # Producto inactivo
    with pytest.raises(ValueError, match="no disponible"):
        crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod_inactivo.id, cantidad=1)

    # Cuenta inexistente
    with pytest.raises(ValueError, match="Cuenta 9999 no existe"):
        crear_pedido(db_session, cuenta_id=9999, producto_id=prod.id, cantidad=1)

def test_flujo_estados_pedido(db_session, datos_semilla):
    """Verifica la entrega de un pedido y la corrección de una entrega por error."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Carlos")

    # 1. Salto directo de espera a entregado (requisito mesero cuando cocina está saturada)
    p_directo = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    p_directo = cambiar_estado_pedido(db_session, p_directo.id, "entregado")
    assert p_directo.estado == "entregado"
    assert p_directo.delivered_at is not None

    # 2. Flujo clásico: espera -> en_proceso -> entregado
    p_clasico = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    assert p_clasico.estado == "espera"
    p_clasico = cambiar_estado_pedido(db_session, p_clasico.id, "en_proceso")
    assert p_clasico.estado == "en_proceso"
    p_clasico = cambiar_estado_pedido(db_session, p_clasico.id, "entregado")
    assert p_clasico.estado == "entregado"

    with pytest.raises(ValueError, match="No se puede cambiar de 'entregado' a 'espera'"):
        cambiar_estado_pedido(db_session, p_clasico.id, "espera")

    # El botón Regresar deshace una entrega marcada por error.
    p_clasico = cambiar_estado_pedido(db_session, p_clasico.id, "en_proceso")
    assert p_clasico.estado == "en_proceso"


def test_devolver_pedido_flujo(db_session, datos_semilla):
    """Verifica que un pedido entregado pueda devolverse con motivo y quedar en devuelto."""
    from app.services.pedido_service import devolver_pedido
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Cliente Devolución")

    pedido = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    # Entregar
    cambiar_estado_pedido(db_session, pedido.id, "entregado")

    # Intentar devolver sin motivo suficiente (< 5 caracteres)
    with pytest.raises(ValueError, match="al menos 5 caracteres"):
        devolver_pedido(db_session, pedido.id, "frío")

    # Devolver válidamente
    pedido_dev = devolver_pedido(db_session, pedido.id, "Comida fría y término crudo")
    assert pedido_dev.estado == "devuelto"
    assert pedido_dev.especificaciones["_motivo_devolucion"] == "Comida fría y término crudo"

    # Cocina lo retoma: devuelto -> en_proceso -> entregado
    pedido_proc = cambiar_estado_pedido(db_session, pedido.id, "en_proceso")
    assert pedido_proc.estado == "en_proceso"
    pedido_ok = cambiar_estado_pedido(db_session, pedido.id, "entregado")
    assert pedido_ok.estado == "entregado"

def test_cancelar_pedido_con_motivo(db_session, datos_semilla):
    """Verifica cancelación con registro de auditoría y motivo obligatorio."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    mesero = datos_semilla["mesero"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Laura")

    pedido = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)

    # Motivo vacío debe fallar
    with pytest.raises(ValueError, match="Motivo debe tener"):
        cancelar_pedido(db_session, pedido.id, motivo="   ", usuario_id=mesero.id)

    # Cancelación válida
    pedido_cancelado = cancelar_pedido(
        db_session, pedido.id, motivo="Cliente cambió de opinión", usuario_id=mesero.id
    )
    assert pedido_cancelado.estado == "cancelado"
    assert pedido_cancelado.cancelado_por_motivo == "Cliente cambió de opinión"
    assert pedido_cancelado.cancelado_por_usuario_id == mesero.id

def test_editar_pedido(db_session, datos_semilla):
    """Verifica la corrección de un pedido en espera."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Marcos")

    pedido = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    
    pedido_editado = editar_pedido(
        db=db_session,
        pedido_id=pedido.id,
        cantidad=3,
        especificaciones={"termino": "bien cocido"}
    )

    assert pedido_editado.cantidad == 3
    assert pedido_editado.especificaciones["termino"] == "bien cocido"
    assert pedido_editado.editado_en is not None
