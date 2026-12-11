import json
import logging

import httpx
import pytest

from app.config.settings import settings
from app.services import ia_provider
from app.services.ia_provider import (
    GEMINI_INTERACTIONS_URL,
    GeminiProvider,
    IANoConfiguradaError,
    IAProvider,
    IARespuestaInvalidaError,
    IAServicioNoDisponibleError,
    OllamaProvider,
    obtener_provider,
)


@pytest.fixture
def patch_sleep(monkeypatch):
    """Evita esperas reales registrando los segundos solicitados a time.sleep."""
    esperas = []
    monkeypatch.setattr(ia_provider.time, "sleep", lambda s: esperas.append(s))
    return esperas


def test_obtener_provider_por_defecto_devuelve_ollama_provider(monkeypatch):
    monkeypatch.setattr(settings, "IA_PROVIDER", "ollama")
    provider = obtener_provider()
    assert isinstance(provider, IAProvider)
    assert isinstance(provider, OllamaProvider)


def test_obtener_provider_devuelve_gemini_provider(monkeypatch):
    monkeypatch.setattr(settings, "IA_PROVIDER", "gemini")
    provider = obtener_provider()
    assert isinstance(provider, IAProvider)
    assert isinstance(provider, GeminiProvider)


def test_obtener_provider_invalido_lanza_error(monkeypatch):
    monkeypatch.setattr(settings, "IA_PROVIDER", "desconocido")
    with pytest.raises(IANoConfiguradaError):
        obtener_provider()


def test_generar_ignora_thought_y_une_model_output(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")
    monkeypatch.setattr(settings, "GEMINI_MODEL", "gemini-3.8-flash")
    monkeypatch.setattr(settings, "GEMINI_TIMEOUT", 25)

    capturado = {}

    def handler(request: httpx.Request) -> httpx.Response:
        capturado["method"] = request.method
        capturado["url"] = str(request.url)
        capturado["api_key"] = request.headers.get("x-goog-api-key")
        capturado["content_type"] = request.headers.get("content-type")
        capturado["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "steps": [
                    {
                        "type": "thought",
                        "content": [{"type": "text", "text": "Razonamiento interno"}],
                    },
                    {
                        "type": "model_output",
                        "content": [
                            {"type": "text", "text": "Primera parte."},
                            {"type": "text", "text": "Segunda parte."},
                        ],
                    },
                    {
                        "type": "model_output",
                        "content": [{"type": "text", "text": "Tercera parte."}],
                    },
                ]
            },
        )

    provider = GeminiProvider(transport=httpx.MockTransport(handler))
    resultado = provider.generar("Instrucción sistema", "¿Ventas de hoy?")

    assert resultado == "Primera parte.\nSegunda parte.\nTercera parte."
    assert capturado["method"] == "POST"
    assert capturado["url"] == GEMINI_INTERACTIONS_URL
    assert capturado["api_key"] == "clave-ficticia-test"
    assert capturado["content_type"] == "application/json"
    assert capturado["body"] == {
        "model": "gemini-3.8-flash",
        "input": "¿Ventas de hoy?",
        "system_instruction": "Instrucción sistema",
        "store": False,
    }


def test_clave_vacia_lanza_error_sin_llamar_red(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    llamadas = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal llamadas
        llamadas += 1
        return httpx.Response(200, json={})

    provider = GeminiProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IANoConfiguradaError):
        provider.generar("sys", "prompt")

    assert llamadas == 0


def test_503_luego_200_reintenta_y_devuelve_texto(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        if intentos == 1:
            return httpx.Response(503, json={"error": "temporal"})
        return httpx.Response(
            200,
            json={
                "steps": [
                    {
                        "type": "model_output",
                        "content": [{"type": "text", "text": "Respuesta recuperada"}],
                    }
                ]
            },
        )

    provider = GeminiProvider(transport=httpx.MockTransport(handler))
    resultado = provider.generar("sys", "prompt")

    assert resultado == "Respuesta recuperada"
    assert intentos == 2
    assert patch_sleep == [1]


def test_503_en_tres_intentos_falla_tras_reintentos(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        return httpx.Response(503, json={"error": "caído"})

    provider = GeminiProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert intentos == 3
    assert patch_sleep == [1, 2]


def test_403_no_reintenta(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        return httpx.Response(403, json={"error": "forbidden"})

    provider = GeminiProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert intentos == 1
    assert patch_sleep == []


def test_timeout_reintenta_y_lanza_servicio_no_disponible(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")
    intentos = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        raise httpx.ReadTimeout("tiempo agotado", request=request)

    provider = GeminiProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert intentos == 3
    assert patch_sleep == [1, 2]


@pytest.mark.parametrize(
    "payload",
    [
        {"steps": []},
        {
            "steps": [
                {
                    "type": "thought",
                    "content": [{"type": "text", "text": "Solo pensamiento"}],
                }
            ]
        },
        {"steps": [{"type": "model_output", "content": []}]},
        {
            "steps": [
                {
                    "type": "model_output",
                    "content": [{"type": "text", "text": "   "}],
                }
            ]
        },
    ],
)
def test_respuesta_sin_texto_lanza_respuesta_invalida(monkeypatch, payload):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "clave-ficticia-test")

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    provider = GeminiProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IARespuestaInvalidaError):
        provider.generar("sys", "prompt")


def test_clave_nunca_aparece_en_errores_ni_logs(monkeypatch, patch_sleep, caplog):
    clave_secreta = "MI-CLAVE-SECRETA-QUE-NO-DEBE-FILTRARSE-999"
    monkeypatch.setattr(settings, "GEMINI_API_KEY", clave_secreta)

    def handler_401(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text=f"Invalid key: {clave_secreta}")

    provider = GeminiProvider(transport=httpx.MockTransport(handler_401))

    with caplog.at_level(logging.DEBUG, logger="app.services.ia_provider"):
        with pytest.raises(IAServicioNoDisponibleError) as exc_info:
            provider.generar("sys", "prompt")

    assert clave_secreta not in str(exc_info.value)
    assert clave_secreta not in caplog.text

    caplog.clear()

    def handler_red(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"Error con clave {clave_secreta}", request=request)

    provider_red = GeminiProvider(transport=httpx.MockTransport(handler_red))

    with caplog.at_level(logging.DEBUG, logger="app.services.ia_provider"):
        with pytest.raises(IAServicioNoDisponibleError) as exc_red:
            provider_red.generar("sys", "prompt")

    assert clave_secreta not in str(exc_red.value)
    assert clave_secreta not in caplog.text


def test_ollama_generar_exito_y_envia_system_prompt(monkeypatch):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")
    monkeypatch.setattr(settings, "OLLAMA_MODEL", "llama3.2:3b")
    monkeypatch.setattr(settings, "OLLAMA_TIMEOUT", 120)

    capturado = {}

    def handler(request: httpx.Request) -> httpx.Response:
        capturado["method"] = request.method
        capturado["url"] = str(request.url)
        capturado["content_type"] = request.headers.get("content-type")
        capturado["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={"message": {"role": "assistant", "content": "Ventas de hoy: $100."}},
        )

    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    resultado = provider.generar("Eres un asistente de solo lectura", "¿Ventas de hoy?")

    assert resultado == "Ventas de hoy: $100."
    assert capturado["method"] == "POST"
    assert capturado["url"] == "http://localhost:11434/api/chat"
    assert capturado["content_type"] == "application/json"
    assert capturado["body"] == {
        "model": "llama3.2:3b",
        "messages": [
            {"role": "system", "content": "Eres un asistente de solo lectura"},
            {"role": "user", "content": "¿Ventas de hoy?"},
        ],
        "stream": False,
    }


def test_ollama_url_con_barra_final(monkeypatch):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434/")
    monkeypatch.setattr(settings, "OLLAMA_MODEL", "llama3.2:3b")

    urls = []

    def handler(request: httpx.Request) -> httpx.Response:
        urls.append(str(request.url))
        return httpx.Response(200, json={"message": {"content": "OK"}})

    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    resultado = provider.generar("sys", "prompt")

    assert resultado == "OK"
    assert urls == ["http://localhost:11434/api/chat"]


def test_ollama_conexion_rechazada_lanza_servicio_no_disponible(
    monkeypatch, patch_sleep
):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused", request=request)

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert patch_sleep == []


def test_ollama_timeout_lanza_servicio_no_disponible(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert patch_sleep == []


def test_ollama_404_modelo_no_encontrado_sin_reintentos(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")
    monkeypatch.setattr(settings, "OLLAMA_MODEL", "llama3.2:3b")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        return httpx.Response(404, json={"error": "model 'llama3.2:3b' not found"})

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError) as exc_info:
        provider.generar("sys", "prompt")

    assert intentos == 1
    assert patch_sleep == []
    assert "llama3.2:3b" in str(exc_info.value)
    assert "docker compose exec ollama ollama pull llama3.2:3b" in str(exc_info.value)


def test_ollama_404_registra_comando_pull_en_log(monkeypatch, caplog):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")
    monkeypatch.setattr(settings, "OLLAMA_MODEL", "llama3.2:3b")

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model 'llama3.2:3b' not found"})

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with caplog.at_level(logging.ERROR, logger="app.services.ia_provider"):
        with pytest.raises(IAServicioNoDisponibleError):
            provider.generar("sys", "prompt")

    assert "docker compose exec ollama ollama pull llama3.2:3b" in caplog.text


def test_ollama_5xx_luego_200_reintenta(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        if intentos == 1:
            return httpx.Response(503, json={"error": "busy"})
        return httpx.Response(200, json={"message": {"content": "Recuperado"}})

    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    resultado = provider.generar("sys", "prompt")

    assert resultado == "Recuperado"
    assert intentos == 2
    assert patch_sleep == [1]


def test_ollama_5xx_agota_reintentos(monkeypatch, patch_sleep):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")
    intentos = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        return httpx.Response(500, json={"error": "out of memory"})

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IAServicioNoDisponibleError):
        provider.generar("sys", "prompt")

    assert intentos == 3
    assert patch_sleep == [1, 2]


@pytest.mark.parametrize(
    "payload",
    [
        {"message": {"content": ""}},
        {"message": {"content": "   "}},
        {"message": {}},
        {},
    ],
)
def test_ollama_respuesta_vacia_lanza_error(monkeypatch, payload):
    monkeypatch.setattr(settings, "OLLAMA_URL", "http://localhost:11434")

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    provider = OllamaProvider(transport=httpx.MockTransport(handler))

    with pytest.raises(IARespuestaInvalidaError):
        provider.generar("sys", "prompt")
