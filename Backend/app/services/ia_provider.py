"""
app/services/ia_provider.py

Abstracción del proveedor de IA generativa y su implementación para la
Interactions API de Gemini.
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
    """Se lanza cuando falta la clave de API del proveedor de IA."""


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
    """Devuelve la instancia por defecto del proveedor de IA."""
    return GeminiProvider()
