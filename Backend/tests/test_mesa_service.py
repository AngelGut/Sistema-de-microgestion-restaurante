import pytest
from app.services.mesa_service import (
    obtener_todas_mesas,
    obtener_mesa,
    obtener_mesa_por_numero,
    obtener_estado_mesa,
    actualizar_estado_mesa,
    marcar_mesa_mantenimiento,
    restaurar_mesa_disponible,
)
from app.services.cuenta_service import crear_cuenta, cerrar_cuenta

def test_obtener_mesas(db_session, datos_semilla):
    """Verifica consulta de mesas por lista, ID y número."""
    mesas = obtener_todas_mesas(db_session)
    assert len(mesas) == 2

    m1 = obtener_mesa(db_session, datos_semilla["mesa1"].id)
    assert m1 is not None
    assert m1.numero == 1

    m2 = obtener_mesa_por_numero(db_session, 2)
    assert m2 is not None
    assert m2.id == datos_semilla["mesa2"].id

def test_dinamica_estado_mesa_segun_cuentas(db_session, datos_semilla):
    """
    Verifica que el estado de la mesa cambie automáticamente a 'ocupada'
    cuando tiene cuentas abiertas, y vuelva a 'disponible' al cerrarlas.
    """
    mesa = datos_semilla["mesa1"]
    assert obtener_estado_mesa(db_session, mesa.id) == "disponible"

    # Abrir cuenta en la mesa
    cuenta = crear_cuenta(db_session, mesa_id=mesa.id, nombre_cliente="Cliente Mesa 1")
    actualizar_estado_mesa(db_session, mesa.id)
    assert obtener_estado_mesa(db_session, mesa.id) == "ocupada"

    # Cerrar cuenta
    cerrar_cuenta(db_session, cuenta.id, metodo_pago="efectivo")
    actualizar_estado_mesa(db_session, mesa.id)
    assert obtener_estado_mesa(db_session, mesa.id) == "disponible"

def test_mesa_mantenimiento(db_session, datos_semilla):
    """Verifica poner y quitar una mesa de mantenimiento."""
    mesa = datos_semilla["mesa2"]
    
    # Poner en mantenimiento
    marcar_mesa_mantenimiento(db_session, mesa.id)
    assert obtener_estado_mesa(db_session, mesa.id) == "mantenimiento"

    # Restaurar a disponible
    restaurar_mesa_disponible(db_session, mesa.id)
    assert obtener_estado_mesa(db_session, mesa.id) == "disponible"
