import pytest
from fastapi.testclient import TestClient

from main import app
from app.config.database import get_db
from app.models import Usuario
from app.services.usuario_service import create_access_token, hash_password

DASHBOARD_ENDPOINTS = [
    "/api/dashboard/resumen",
    "/api/dashboard/top-productos",
    "/api/dashboard/cancelaciones",
    "/api/dashboard/tendencia-ventas",
    "/api/dashboard/actividad-reciente",
]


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


@pytest.fixture
def tokens_por_rol(db_session):
    """Crea un usuario activo por cada rol y retorna sus JWT Bearer tokens."""
    roles = ("admin", "cajero", "mesero", "cocinero")
    usuarios = {}
    for rol in roles:
        usuario = Usuario(
            nombre=f"Usuario {rol}",
            username=f"{rol}_permisos_test",
            password_hash=hash_password("pass1234"),
            rol=rol,
            activo=True,
        )
        db_session.add(usuario)
        usuarios[rol] = usuario
    db_session.commit()

    return {
        rol: create_access_token(usuario.id, usuario.rol)[0]
        for rol, usuario in usuarios.items()
    }


@pytest.mark.parametrize("endpoint", DASHBOARD_ENDPOINTS)
def test_dashboard_sin_token_retorna_401(client, endpoint):
    """Todos los endpoints del dashboard exigen autenticación (401 sin token)."""
    response = client.get(endpoint)
    assert response.status_code == 401


@pytest.mark.parametrize("endpoint", DASHBOARD_ENDPOINTS)
@pytest.mark.parametrize("rol", ["mesero", "cocinero"])
def test_dashboard_roles_no_autorizados_retorna_403(
    client, tokens_por_rol, endpoint, rol
):
    """Los roles mesero y cocinero reciben 403 en todos los endpoints del dashboard."""
    headers = {"Authorization": f"Bearer {tokens_por_rol[rol]}"}
    response = client.get(endpoint, headers=headers)
    assert response.status_code == 403


@pytest.mark.parametrize("endpoint", DASHBOARD_ENDPOINTS)
@pytest.mark.parametrize("rol", ["admin", "cajero"])
def test_dashboard_roles_autorizados_retorna_200(
    client, tokens_por_rol, endpoint, rol
):
    """Los roles admin y cajero acceden con éxito (200) a todos los endpoints del dashboard."""
    headers = {"Authorization": f"Bearer {tokens_por_rol[rol]}"}
    response = client.get(endpoint, headers=headers)
    assert response.status_code == 200
