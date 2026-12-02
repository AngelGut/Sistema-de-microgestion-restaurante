import pytest
from fastapi.testclient import TestClient

from main import app
from app.config.database import get_db
from app.config.settings import settings
from app.models import Usuario
from app.routers.asistente import get_ia_provider
from app.services.ia_provider import (
    IANoConfiguradaError,
    IAProvider,
    IARespuestaInvalidaError,
    IAServicioNoDisponibleError,
)
from app.services.usuario_service import create_access_token, hash_password

ENDPOINT_CONSULTAR = "/api/asistente/consultar"


class ProveedorSimuladoRouter(IAProvider):
    """Proveedor simulado para pruebas del router sin llamadas a internet."""

    def __init__(self, respuesta: str = "Ventas estables hoy.", error: Exception | None = None):
        self.respuesta = respuesta
        self.error = error

    def generar(self, system_instruction: str, prompt: str) -> str:
        if self.error is not None:
            raise self.error
        return self.respuesta


@pytest.fixture
def client(db_session):
    """Cliente HTTP de prueba inyectando BD en memoria y proveedor simulado."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_ia_provider] = lambda: ProveedorSimuladoRouter()
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def tokens_por_rol(db_session):
    """Crea un usuario activo por cada rol y retorna sus JWT Bearer tokens."""
    roles = ("admin", "cajero", "mesero", "cocinero")
    usuarios = {}
    for rol in roles:
        usuario = Usuario(
            nombre=f"Usuario {rol}",
            username=f"{rol}_asistente_test",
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


def test_asistente_sin_token_retorna_401(client):
    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Cómo van las ventas?", "periodo": "hoy"},
    )
    assert response.status_code == 401


@pytest.mark.parametrize("rol", ["mesero", "cocinero", "cajero"])
def test_asistente_roles_no_admin_retornan_403(client, tokens_por_rol, rol):
    headers = {"Authorization": f"Bearer {tokens_por_rol[rol]}"}
    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Cómo van las ventas?", "periodo": "hoy"},
        headers=headers,
    )
    assert response.status_code == 403


def test_asistente_admin_retorna_200_con_respuesta_y_datos_referencia(
    client, tokens_por_rol
):
    headers = {"Authorization": f"Bearer {tokens_por_rol['admin']}"}
    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Cómo van las ventas?", "periodo": "hoy"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["respuesta"] == "Ventas estables hoy."
    assert data["periodo"] == "hoy"
    assert isinstance(data["datos_referencia"], dict)
    assert data["datos_referencia"]["periodo"] == "hoy"


def test_asistente_periodo_invalido_retorna_400(client, tokens_por_rol):
    headers = {"Authorization": f"Bearer {tokens_por_rol['admin']}"}
    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Cómo van las ventas?", "periodo": "anual"},
        headers=headers,
    )
    assert response.status_code == 400


@pytest.mark.parametrize(
    ("pregunta", "codigo_esperado"),
    [
        ("", 422),
        ("   ", 400),
        ("a" * 501, 422),
    ],
)
def test_asistente_pregunta_invalida(client, tokens_por_rol, pregunta, codigo_esperado):
    headers = {"Authorization": f"Bearer {tokens_por_rol['admin']}"}
    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": pregunta, "periodo": "hoy"},
        headers=headers,
    )
    assert response.status_code == codigo_esperado


@pytest.mark.parametrize(
    ("exc", "codigo_esperado", "mensaje_esperado"),
    [
        (
            IANoConfiguradaError("detalle interno sin clave"),
            503,
            "El asistente no está configurado",
        ),
        (
            IAServicioNoDisponibleError("timeout interno con detalles"),
            503,
            "El servicio de IA no está disponible, intenta de nuevo en unos minutos",
        ),
        (
            IARespuestaInvalidaError("steps vacío interno"),
            502,
            "El asistente no pudo generar una respuesta válida",
        ),
    ],
)
def test_asistente_traduce_excepciones_del_proveedor(
    client, tokens_por_rol, exc, codigo_esperado, mensaje_esperado
):
    app.dependency_overrides[get_ia_provider] = lambda: ProveedorSimuladoRouter(error=exc)
    headers = {"Authorization": f"Bearer {tokens_por_rol['admin']}"}

    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Resumen del día?", "periodo": "hoy"},
        headers=headers,
    )

    assert response.status_code == codigo_esperado
    assert response.json()["detail"] == mensaje_esperado


def test_asistente_error_no_expone_clave_ni_texto_excepcion(
    client, tokens_por_rol, monkeypatch
):
    clave_ficticia = "CLAVE-SECRETA-ROUTER-TEST-999"
    detalle_interno = f"Fallo interno con clave {clave_ficticia}"
    monkeypatch.setattr(settings, "GEMINI_API_KEY", clave_ficticia)
    app.dependency_overrides[get_ia_provider] = lambda: ProveedorSimuladoRouter(
        error=IAServicioNoDisponibleError(detalle_interno)
    )
    headers = {"Authorization": f"Bearer {tokens_por_rol['admin']}"}

    response = client.post(
        ENDPOINT_CONSULTAR,
        json={"pregunta": "¿Resumen del día?", "periodo": "hoy"},
        headers=headers,
    )

    assert response.status_code == 503
    cuerpo = response.text
    assert clave_ficticia not in cuerpo
    assert detalle_interno not in cuerpo
