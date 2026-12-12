"""
app/services/ia_provider.py

Abstracción del proveedor de IA generativa y sus implementaciones para
Ollama (/api/chat) y Gemini (Interactions API).
"""

from abc import ABC, abstractmethod
import logging
import time
from typing import Optional

import httpx

from app.config.settings import settings

logger = logging.getLogger(__name__)

GEMINI_INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
CODIGOS_REINTENTABLES = frozenset({429, 500, 502, 503, 504})
CODIGOS_NO_REINTENTABLES = frozenset({400, 401, 403})
MAX_INTENTOS = 3
ESPERAS_REINTENTO = (1, 2)


class IANoConfiguradaError(Exception):
    """Se lanza cuando falta configuración obligatoria del proveedor de IA."""


class IAServicioNoDisponibleError(Exception):
    """Se lanza cuando el proveedor de IA falla tras reintentos, timeout o rechazo."""


class IARespuestaInvalidaError(Exception):
    """Se lanza cuando la respuesta del proveedor no contiene texto válido."""


class IAProvider(ABC):
    """Contrato base para proveedores de modelos de lenguaje."""

    @abstractmethod
    def generar(self, system_instruction: str, prompt: str) -> str:
        """Genera una respuesta de texto a partir de instrucciones y prompt."""


def _extraer_texto_respuesta(data: object) -> str:
    """Extrae y une el texto de los pasos `model_output`, ignorando `thought`."""
    if not isinstance(data, dict):
        raise IARespuestaInvalidaError("La respuesta del proveedor IA no tiene formato JSON válido.")

    steps = data.get("steps")
    if not isinstance(steps, list):
        raise IARespuestaInvalidaError("La respuesta del proveedor IA no contiene pasos.")

    partes: list[str] = []
    for step in steps:
        if not isinstance(step, dict):
            continue
        if step.get("type") != "model_output":
            continue

        content = step.get("content")
        if not isinstance(content, list):
            continue

        for bloque in content:
            if not isinstance(bloque, dict):
                continue
            if bloque.get("type") != "text":
                continue
            texto = bloque.get("text")
            if isinstance(texto, str) and texto.strip():
                partes.append(texto)

    resultado = "\n".join(partes).strip()
    if not resultado:
        raise IARespuestaInvalidaError("La respuesta del proveedor IA no contiene texto.")
    return resultado


def _extraer_texto_ollama(data: object) -> str:
    """Extrae `message.content` de la respuesta de Ollama `/api/chat`."""
    if not isinstance(data, dict):
        raise IARespuestaInvalidaError("La respuesta de Ollama no tiene formato JSON válido.")

    message = data.get("message")
    if not isinstance(message, dict):
        raise IARespuestaInvalidaError("La respuesta de Ollama no contiene el campo 'message'.")

    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise IARespuestaInvalidaError("La respuesta de Ollama está vacía.")

    return content.strip()


class OllamaProvider(IAProvider):
    """Implementación de IAProvider contra el endpoint `/api/chat` de Ollama."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        self._base_url = base_url
        self._model = model
        self._timeout = timeout
        self._transport = transport

    def _resolver_config(self) -> tuple[str, str, int]:
        base_url = settings.OLLAMA_URL if self._base_url is None else self._base_url
        model = settings.OLLAMA_MODEL if self._model is None else self._model
        timeout = settings.OLLAMA_TIMEOUT if self._timeout is None else self._timeout
        return base_url, model, timeout

    def _crear_cliente(self, timeout: int) -> httpx.Client:
        kwargs: dict = {"timeout": timeout}
        if self._transport is not None:
            kwargs["transport"] = self._transport
        return httpx.Client(**kwargs)

    def generar(self, system_instruction: str, prompt: str) -> str:
        """Envía el prompt a Ollama `/api/chat` tolerando errores y reintentando 5xx."""
        base_url, model, timeout = self._resolver_config()
        if not base_url or not base_url.strip():
            raise IANoConfiguradaError(
                "El asistente de IA no está configurado: falta OLLAMA_URL."
            )

        url = f"{base_url.strip().rstrip('/')}/api/chat"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
        }

        with self._crear_cliente(timeout) as client:
            for intento in range(1, MAX_INTENTOS + 1):
                try:
                    response = client.post(
                        url,
                        headers={"Content-Type": "application/json"},
                        json=payload,
                    )
                except httpx.TimeoutException as exc:
                    logger.warning("Timeout al esperar respuesta de Ollama.")
                    raise IAServicioNoDisponibleError(
                        "El servicio de Ollama excedió el tiempo de espera."
                    ) from exc
                except httpx.RequestError as exc:
                    logger.warning("No se pudo conectar con Ollama.")
                    raise IAServicioNoDisponibleError(
                        "No se pudo conectar con el servicio de Ollama."
                    ) from exc

                status_code = response.status_code
                if 200 <= status_code < 300:
                    try:
                        data = response.json()
                    except ValueError as exc:
                        raise IARespuestaInvalidaError(
                            "La respuesta de Ollama no es JSON válido."
                        ) from exc
                    return _extraer_texto_ollama(data)

                if status_code == 404:
                    logger.error(
                        "Modelo de Ollama '%s' no encontrado (HTTP 404). "
                        "Ejecuta: docker compose exec ollama ollama pull %s",
                        model,
                        model,
                    )
                    raise IAServicioNoDisponibleError(
                        f"El modelo de Ollama '{model}' no está descargado. "
                        f"Ejecuta: docker compose exec ollama ollama pull {model}"
                    )

                if 500 <= status_code < 600:
                    logger.warning(
                        "Ollama respondió HTTP %s (intento %s/%s).",
                        status_code,
                        intento,
                        MAX_INTENTOS,
                    )
                    if intento < MAX_INTENTOS:
                        time.sleep(ESPERAS_REINTENTO[intento - 1])
                        continue
                    raise IAServicioNoDisponibleError(
                        f"El servicio de Ollama no está disponible (HTTP {status_code})."
                    )

                logger.error("Ollama devolvió estado HTTP inesperado %s.", status_code)
                raise IAServicioNoDisponibleError(
                    f"El servicio de Ollama devolvió un error inesperado (HTTP {status_code})."
                )

        raise IAServicioNoDisponibleError("El servicio de Ollama no está disponible.")


class GeminiProvider(IAProvider):
    """Implementación de IAProvider contra la Interactions API de Gemini."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._transport = transport

    def _resolver_config(self) -> tuple[str, str, int]:
        api_key = settings.GEMINI_API_KEY if self._api_key is None else self._api_key
        model = settings.GEMINI_MODEL if self._model is None else self._model
        timeout = settings.GEMINI_TIMEOUT if self._timeout is None else self._timeout
        return api_key, model, timeout

    def _crear_cliente(self, timeout: int) -> httpx.Client:
        kwargs: dict = {"timeout": timeout}
        if self._transport is not None:
            kwargs["transport"] = self._transport
        return httpx.Client(**kwargs)

    def generar(self, system_instruction: str, prompt: str) -> str:
        """Envía el prompt a Gemini Interactions API con reintentos acotados."""
        api_key, model, timeout = self._resolver_config()
        if not api_key or not api_key.strip():
            raise IANoConfiguradaError(
                "El asistente de IA no está configurado: falta GEMINI_API_KEY."
            )

        headers = {
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "input": prompt,
            "system_instruction": system_instruction,
            "store": False,
        }

        with self._crear_cliente(timeout) as client:
            for intento in range(1, MAX_INTENTOS + 1):
                try:
                    response = client.post(
                        GEMINI_INTERACTIONS_URL,
                        headers=headers,
                        json=payload,
                    )
                except httpx.TimeoutException as exc:
                    logger.warning(
                        "Timeout al llamar al proveedor IA (intento %s/%s).",
                        intento,
                        MAX_INTENTOS,
                    )
                    if intento < MAX_INTENTOS:
                        time.sleep(ESPERAS_REINTENTO[intento - 1])
                        continue
                    raise IAServicioNoDisponibleError(
                        "El servicio de IA excedió el tiempo de espera."
                    ) from exc
                except httpx.RequestError as exc:
                    logger.warning(
                        "Error de red al llamar al proveedor IA (intento %s/%s).",
                        intento,
                        MAX_INTENTOS,
                    )
                    if intento < MAX_INTENTOS:
                        time.sleep(ESPERAS_REINTENTO[intento - 1])
                        continue
                    raise IAServicioNoDisponibleError(
                        "No se pudo conectar con el servicio de IA."
                    ) from exc

                status_code = response.status_code
                if 200 <= status_code < 300:
                    try:
                        data = response.json()
                    except ValueError as exc:
                        raise IARespuestaInvalidaError(
                            "La respuesta del proveedor IA no es JSON válido."
                        ) from exc
                    return _extraer_texto_respuesta(data)

                if status_code in CODIGOS_REINTENTABLES:
                    logger.warning(
                        "Proveedor IA respondió HTTP %s (intento %s/%s).",
                        status_code,
                        intento,
                        MAX_INTENTOS,
                    )
                    if intento < MAX_INTENTOS:
                        time.sleep(ESPERAS_REINTENTO[intento - 1])
                        continue
                    raise IAServicioNoDisponibleError(
                        f"El servicio de IA no está disponible (HTTP {status_code})."
                    )

                if status_code in CODIGOS_NO_REINTENTABLES:
                    logger.error(
                        "Proveedor IA rechazó la solicitud con HTTP %s.",
                        status_code,
                    )
                    raise IAServicioNoDisponibleError(
                        f"El servicio de IA rechazó la solicitud (HTTP {status_code})."
                    )

                logger.error(
                    "Proveedor IA devolvió estado HTTP inesperado %s.",
                    status_code,
                )
                raise IAServicioNoDisponibleError(
                    f"El servicio de IA devolvió un error inesperado (HTTP {status_code})."
                )

        raise IAServicioNoDisponibleError("El servicio de IA no está disponible.")


def obtener_provider() -> IAProvider:
    """Devuelve la instancia del proveedor configurado en `settings.IA_PROVIDER`."""
    nombre = (settings.IA_PROVIDER or "ollama").strip().lower()
    if nombre == "ollama":
        return OllamaProvider()
    if nombre == "gemini":
        return GeminiProvider()
    raise IANoConfiguradaError(
        f"Proveedor de IA no soportado: '{settings.IA_PROVIDER}'. Usa 'ollama' o 'gemini'."
    )
