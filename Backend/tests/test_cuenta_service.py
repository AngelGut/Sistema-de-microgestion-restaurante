import pytest
from app.services.cuenta_service import (
    crear_cuenta,
    obtener_cuenta,
    listar_cuentas_por_estado,
    actualizar_cuenta,
    obtener_cuenta_con_pedidos,
    calcular_total_cuenta,
    contar_items_pendientes,
    puede_cerrar_cuenta,
    cerrar_cuenta,
)
from app.services.pedido_service import crear_pedido, cambiar_estado_pedido, cancelar_pedido

def test_crear_cuenta_secuencial(db_session, datos_semilla):
    """Verifica la asignación del correlativo secuencial incremental."""
    mesa = datos_semilla["mesa1"]
    c1 = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Cliente 1")
    c2 = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Cliente 2")

    assert c1.numero_secuencial == 1
    assert c2.numero_secuencial == 2
    assert c1.estado == "abierta"
    assert c1.total == 0.0

def test_calcular_total_cuenta_con_pedidos_y_cancelados(db_session, datos_semilla):
    """Verifica que el cálculo del total sume solo pedidos activos e ignore cancelados."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]  # precio 10.0
    adic = datos_semilla["adic1"]  # precio extra 2.5
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Grupo Amigos")

    # Pedido 1: 2 hamburguesas normales = $20.0
    p1 = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=2)
    # Pedido 2: 1 hamburguesa con extra queso = $12.50
    p2 = crear_pedido(
        db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1, adicionales_ids=[adic.id]
    )
    # Pedido 3: 1 hamburguesa normal que luego se cancela
    p3 = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    cancelar_pedido(db_session, p3.id, motivo="Error al ordenar")

    total = calcular_total_cuenta(db_session, cuenta.id)
    assert total == 32.50

def test_validar_y_cerrar_cuenta(db_session, datos_semilla):
    """
    Verifica que una cuenta NO pueda cerrarse con pedidos pendientes ('espera', 'en_proceso'),
    y que al completar las entregas se pueda cerrar calculando total y método de pago.
    """
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Valeria")

    p1 = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)

    # 1. Intentar cerrar cuando el pedido está en espera
    puede, error = puede_cerrar_cuenta(db_session, cuenta.id)
    assert puede is False
    assert "Items pendientes" in error

    with pytest.raises(ValueError, match="Items pendientes"):
        cerrar_cuenta(db_session, cuenta.id, metodo_pago="tarjeta")

    # 2. Pasar pedido a en_proceso y volver a validar
    cambiar_estado_pedido(db_session, p1.id, "en_proceso")
    assert contar_items_pendientes(db_session, cuenta.id) == 1

    # 3. Entregar pedido
    cambiar_estado_pedido(db_session, p1.id, "entregado")
    assert contar_items_pendientes(db_session, cuenta.id) == 0

    puede, error = puede_cerrar_cuenta(db_session, cuenta.id)
    assert puede is True
    assert error is None

    # 4. Cerrar cuenta con propina y pago
    cuenta_cerrada = cerrar_cuenta(
        db_session, cuenta.id, metodo_pago="efectivo", propina=2.0
    )
    assert cuenta_cerrada.estado == "cerrada"
    assert cuenta_cerrada.total == 10.0
    assert cuenta_cerrada.propina == 2.0
    assert cuenta_cerrada.metodo_pago == "efectivo"
    assert cuenta_cerrada.closed_at is not None

def test_actualizar_nombre_cliente(db_session, datos_semilla):
    """Verifica actualización de nombre de cliente en la cuenta."""
    mesa = datos_semilla["mesa1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Nombre Inicial")
    cuenta_act = actualizar_cuenta(db_session, cuenta.id, nombre_cliente="Nombre Corregido")
    assert cuenta_act.nombre_cliente == "Nombre Corregido"

def test_cuenta_no_cierra_con_pedido_devuelto(db_session, datos_semilla):
    """Verifica que un pedido en estado 'devuelto' bloquee el cierre de la cuenta."""
    from app.services.pedido_service import devolver_pedido
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Cliente Reclamo")

    pedido = crear_pedido(db_session, cuenta_id=cuenta.id, producto_id=prod.id, cantidad=1)
    cambiar_estado_pedido(db_session, pedido.id, "entregado")

    # Puede cerrar cuando está entregado
    puede, _ = puede_cerrar_cuenta(db_session, cuenta.id)
    assert puede is True

    # Se devuelve el pedido
    devolver_pedido(db_session, pedido.id, "Carne fría o mal cocida")

    # Ya no debe poder cerrar
    puede, error = puede_cerrar_cuenta(db_session, cuenta.id)
    assert puede is False
    assert "Items pendientes" in error

    with pytest.raises(ValueError, match="Items pendientes"):
        cerrar_cuenta(db_session, cuenta.id, metodo_pago="efectivo")
