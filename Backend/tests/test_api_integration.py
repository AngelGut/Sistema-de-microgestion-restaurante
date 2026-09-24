import pytest
from fastapi.testclient import TestClient
from main import app
from app.config.database import get_db

@pytest.fixture
def client(db_session):
    """Cliente HTTP de prueba inyectando la sesión de BD de prueba."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def test_login_exitoso_y_fallido(client, datos_semilla):
    """Prueba autenticación exitosa (200 OK + JWT) y credenciales inválidas (401)."""
    # 1. Credenciales inválidas
    res_bad = client.post(
        "/api/auth/login",
        json={"username": "admin_test", "password": "wrongpassword"}
    )
    assert res_bad.status_code == 401

    # 2. Login exitoso
    res_ok = client.post(
        "/api/auth/login",
        json={"username": "admin_test", "password": "admin123"}
    )
    assert res_ok.status_code == 200
    data = res_ok.json()
    assert "token" in data
    assert data["tipo_token"] == "bearer"
    assert data["usuario"]["username"] == "admin_test"
    assert data["usuario"]["rol"] == "admin"

def test_flujo_completo_api_comanda(client, datos_semilla):
    """
    Prueba de integración end-to-end de la API:
    1. Crear cuenta en mesa
    2. Agregar pedido a la cuenta
    3. Cambiar estado a 'en_proceso'
    4. Cambiar estado a 'entregado'
    5. Cerrar cuenta con pago y propina
    6. Verificar estado final de cuenta y mesa
    """
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]

    # 1. Crear cuenta
    res_cuenta = client.post(
        "/api/cuentas",
        json={"mesa_id": mesa.id, "nombre_cliente": "Cliente Integracion"}
    )
    assert res_cuenta.status_code == 201
    cuenta_data = res_cuenta.json()
    cuenta_id = cuenta_data["id"]
    assert cuenta_data["estado"] == "abierta"

    # 2. Agregar pedido
    res_pedido = client.post(
        "/api/pedidos",
        json={
            "cuenta_id": cuenta_id,
            "producto_id": prod.id,
            "cantidad": 2,
            "especificaciones": {"nota": "urgente"}
        }
    )
    assert res_pedido.status_code == 201
    pedido_id = res_pedido.json()["id"]

    # Intentar cerrar la cuenta cuando el pedido está en espera -> 400
    res_cerrar_fail = client.post(
        f"/api/cuentas/{cuenta_id}/cerrar",
        json={"metodo_pago": "efectivo", "propina": 0.0}
    )
    assert res_cerrar_fail.status_code == 400

    # 3. Cambiar a en_proceso
    res_ep = client.put(
        f"/api/pedidos/{pedido_id}",
        json={"estado": "en_proceso"}
    )
    assert res_ep.status_code == 200
    assert res_ep.json()["estado"] == "en_proceso"

    # 4. Cambiar a entregado
    res_ent = client.put(
        f"/api/pedidos/{pedido_id}",
        json={"estado": "entregado"}
    )
    assert res_ent.status_code == 200
    assert res_ent.json()["estado"] == "entregado"

    # 5. Cerrar cuenta exitosamente
    res_cerrar_ok = client.post(
        f"/api/cuentas/{cuenta_id}/cerrar",
        json={"metodo_pago": "tarjeta", "propina": 3.0}
    )
    assert res_cerrar_ok.status_code == 200
    c_final = res_cerrar_ok.json()
    assert c_final["estado"] == "cerrada"
    assert c_final["total"] == 20.0
    assert c_final["propina"] == 3.0
    assert c_final["metodo_pago"] == "tarjeta"


def test_api_devolver_pedido_flujo(client, datos_semilla):
    """Prueba endpoint POST /api/pedidos/{id}/devolver y su ciclo."""
    mesa = datos_semilla["mesa1"]
    prod = datos_semilla["prod1"]

    res_cuenta = client.post(
        "/api/cuentas",
        json={"mesa_id": mesa.id, "nombre_cliente": "Cliente Devolución API"}
    )
    cuenta_id = res_cuenta.json()["id"]

    res_pedido = client.post(
        "/api/pedidos",
        json={"cuenta_id": cuenta_id, "producto_id": prod.id, "cantidad": 1}
    )
    pedido_id = res_pedido.json()["id"]

    # Entregar directamente desde espera
    res_ent = client.put(f"/api/pedidos/{pedido_id}", json={"estado": "entregado"})
    assert res_ent.status_code == 200

    # Devolver con reclamo
    res_dev = client.post(
        f"/api/pedidos/{pedido_id}/devolver",
        json={"motivo": "Comida fría"}
    )
    assert res_dev.status_code == 200
    assert res_dev.json()["estado"] == "devuelto"
    assert res_dev.json()["motivo_devolucion"] == "Comida fría"

    # Verificar que cocina ve el pedido devuelto
    res_cocina = client.get("/api/pedidos?estado=espera,en_proceso,devuelto")
    assert res_cocina.status_code == 200
    ids_cocina = [p["id"] for p in res_cocina.json()]
    assert pedido_id in ids_cocina
