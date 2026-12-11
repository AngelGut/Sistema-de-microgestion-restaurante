from datetime import datetime, timedelta
import json

import pytest

from app.config.settings import settings
from app.models import Cuenta, Pedido
from app.services.asistente_service import construir_datos, consultar
from app.services.ia_provider import (
    IANoConfiguradaError,
    IAProvider,
    IARespuestaInvalidaError,
    IAServicioNoDisponibleError,
)
from app.services.reporte_service import obtener_resumen, rango_fechas
import app.services.reporte_service as reporte_service


class ProveedorSimulado(IAProvider):
    """Proveedor en memoria para pruebas sin acceso a red."""

    def __init__(self, respuesta: str = "Resumen generado", error: Exception | None = None):
        self.respuesta = respuesta
        self.error = error
        self.llamadas: list[dict[str, str]] = []

    def generar(self, system_instruction: str, prompt: str) -> str:
        self.llamadas.append(
            {"system_instruction": system_instruction, "prompt": prompt}
        )
        if self.error is not None:
            raise self.error
        return self.respuesta


def test_construir_datos_periodo_sin_datos(db_session):
    datos = construir_datos(db_session, "hoy")

    assert datos["periodo"] == "hoy"
    assert datos["rango_fechas"]["zona_horaria"] == "UTC"
    assert datos["ventas_totales"] is None
    assert datos["delta_ventas_pct"] is None
    assert datos["ticket_promedio"] is None
    assert datos["tiempo_promedio_cocina"] is None
    assert datos["tiempo_maximo_cocina"] is None
    assert datos["transacciones"] == 0
    assert datos["top_productos"] == []
    assert datos["cancelaciones_cantidad"] == 0
    assert datos["cancelaciones_monto"] == 0.0
    assert len(datos["datos_faltantes"]) == 4


def test_construir_datos_con_datos_conocidos_coincide_con_reporte_service(
    db_session, datos_semilla
):
    inicio_hoy, _ = rango_fechas("hoy")
    ayer = inicio_hoy - timedelta(hours=12)

    mesa1 = datos_semilla["mesa1"]
    prod1 = datos_semilla["prod1"]
    mesero = datos_semilla["mesero"]

    cuenta_ayer = Cuenta(
        mesa_id=mesa1.id,
        numero_secuencial=1,
        nombre_cliente="Cliente Ayer",
        estado="cerrada",
        total=50.0,
        metodo_pago="efectivo",
        created_at=ayer,
        closed_at=ayer,
    )
    cuenta_hoy = Cuenta(
        mesa_id=mesa1.id,
        numero_secuencial=2,
        nombre_cliente="Cliente Hoy",
        estado="cerrada",
        total=100.0,
        metodo_pago="tarjeta",
        created_at=inicio_hoy + timedelta(minutes=5),
        closed_at=inicio_hoy + timedelta(minutes=25),
    )
    db_session.add_all([cuenta_ayer, cuenta_hoy])
    db_session.commit()

    pedido_entregado = Pedido(
        cuenta_id=cuenta_hoy.id,
        producto_id=prod1.id,
        cantidad=2,
        precio_unitario=prod1.precio,
        estado="entregado",
        created_at=inicio_hoy + timedelta(minutes=5),
        delivered_at=inicio_hoy + timedelta(minutes=20),
    )
    pedido_cancelado = Pedido(
        cuenta_id=cuenta_hoy.id,
        producto_id=prod1.id,
        cantidad=1,
        precio_unitario=prod1.precio,
        estado="cancelado",
        cancelado_por_motivo="Error en comanda",
        cancelado_por_usuario_id=mesero.id,
        created_at=inicio_hoy + timedelta(minutes=10),
    )
    db_session.add_all([pedido_entregado, pedido_cancelado])
    db_session.commit()

    resumen = obtener_resumen(db_session, "hoy")
    datos = construir_datos(db_session, "hoy")

    assert datos["ventas_totales"] == round(resumen["ventas_totales"], 2)
    assert datos["delta_ventas_pct"] == round(resumen["delta_ventas_pct"], 1)
    assert datos["transacciones"] == resumen["transacciones"]
    assert datos["ticket_promedio"] == round(resumen["ticket_promedio"], 2)
    assert datos["tiempo_promedio_cocina"] == round(resumen["tiempo_promedio_cocina"], 1)
    assert datos["tiempo_maximo_cocina"] == round(resumen["tiempo_maximo_cocina"], 1)
    assert datos["cancelaciones_cantidad"] == resumen["cancelaciones_cantidad"]
    assert datos["cancelaciones_monto"] == round(resumen["cancelaciones_monto"], 2)
    assert datos["pedidos_activos"] == resumen["pedidos_activos"]
    assert datos["datos_faltantes"] == []
    assert datos["top_productos"] == [
        {
            "nombre": prod1.nombre,
            "cantidad": 2,
            "ingresos": 20.0,
        }
    ]


def test_construir_datos_cerca_medianoche_utc(db_session, datos_semilla, monkeypatch):
    """Simula ejecución a las 00:05 UTC para verificar independencia de la hora."""

    class MedianocheDatetime(datetime):
        @classmethod
        def utcnow(cls):
            return cls(2026, 12, 10, 0, 5, 0)

    monkeypatch.setattr(reporte_service, "datetime", MedianocheDatetime)
    test_construir_datos_con_datos_conocidos_coincide_con_reporte_service(
        db_session, datos_semilla
    )


def test_consultar_excluye_nombre_cliente_y_motivo_cancelacion(
    db_session, datos_semilla
):
    inicio_hoy, _ = rango_fechas("hoy")
    mesa1 = datos_semilla["mesa1"]
    prod1 = datos_semilla["prod1"]
    admin = datos_semilla["admin"]

    nombre_cliente_sensible = "CLIENTE_PRIVADO_MARIA_LOPEZ_991"
    motivo_sensible = "MOTIVO_CANCELACION_SECRETO_882"

    cuenta_abierta = Cuenta(
        mesa_id=mesa1.id,
        numero_secuencial=10,
        nombre_cliente=nombre_cliente_sensible,
        estado="abierta",
        created_at=inicio_hoy + timedelta(minutes=5),
    )
    db_session.add(cuenta_abierta)
    db_session.commit()

    pedido_cancelado = Pedido(
        cuenta_id=cuenta_abierta.id,
        producto_id=prod1.id,
        cantidad=1,
        precio_unitario=prod1.precio,
        estado="cancelado",
        cancelado_por_motivo=motivo_sensible,
        cancelado_por_usuario_id=admin.id,
        created_at=inicio_hoy + timedelta(minutes=10),
    )
    db_session.add(pedido_cancelado)
    db_session.commit()

    provider = ProveedorSimulado(respuesta="Solo 1 cancelación registrada.")
    resultado = consultar(
        db_session, "¿Cuántas cancelaciones hubo hoy?", "hoy", provider=provider
    )

    assert len(provider.llamadas) == 1
    prompt_enviado = provider.llamadas[0]["prompt"]
    sys_enviado = provider.llamadas[0]["system_instruction"]
    datos_serializados = json.dumps(resultado["datos_referencia"], ensure_ascii=False)

    assert nombre_cliente_sensible not in prompt_enviado
    assert nombre_cliente_sensible not in sys_enviado
    assert nombre_cliente_sensible not in datos_serializados
    assert motivo_sensible not in prompt_enviado
    assert motivo_sensible not in sys_enviado
    assert motivo_sensible not in datos_serializados
    assert admin.username not in prompt_enviado
    assert resultado["respuesta"] == "Solo 1 cancelación registrada."
    assert resultado["periodo"] == "hoy"


def test_consultar_valida_periodo_y_pregunta(db_session):
    provider = ProveedorSimulado()

    with pytest.raises(ValueError):
        construir_datos(db_session, "anual")

    with pytest.raises(ValueError):
        consultar(db_session, "¿Cómo van las ventas?", "anual", provider=provider)

    with pytest.raises(ValueError):
        consultar(db_session, "", "hoy", provider=provider)

    with pytest.raises(ValueError):
        consultar(db_session, "   ", "hoy", provider=provider)

    with pytest.raises(ValueError):
        consultar(db_session, "a" * 501, "hoy", provider=provider)

    assert provider.llamadas == []


@pytest.mark.parametrize(
    "exc",
    [
        IANoConfiguradaError("sin clave"),
        IAServicioNoDisponibleError("caído"),
        IARespuestaInvalidaError("vacía"),
    ],
)
def test_consultar_propaga_excepciones_del_proveedor(db_session, exc):
    provider = ProveedorSimulado(error=exc)

    with pytest.raises(type(exc)):
        consultar(db_session, "¿Ventas de hoy?", "hoy", provider=provider)


def test_consultar_no_incluye_clave_api_en_prompt(db_session, monkeypatch):
    clave_ficticia = "CLAVE-SECRETA-GEMINI-NO-EXPONER-777"
    monkeypatch.setattr(settings, "GEMINI_API_KEY", clave_ficticia)

    provider = ProveedorSimulado(respuesta="Todo bien.")
    consultar(db_session, "Dame un resumen de hoy", "hoy", provider=provider)

    llamada = provider.llamadas[0]
    assert clave_ficticia not in llamada["prompt"]
    assert clave_ficticia not in llamada["system_instruction"]


def test_system_prompt_instruye_lenguaje_natural_sin_jerga_tecnica(db_session):
    provider = ProveedorSimulado(respuesta="No hay datos en el período consultado.")
    consultar(
        db_session,
        "¿Cuál fue el tiempo promedio de cocina?",
        "semana",
        provider=provider,
    )

    sys_prompt = provider.llamadas[0]["system_instruction"]
    sys_lower = sys_prompt.lower()

    assert "español" in sys_lower
    assert "breve" in sys_lower
    assert "no inventes" in sys_lower or "nunca inventes" in sys_lower
    assert "cifra" in sys_lower
    assert "json" in sys_lower
    assert "datos_faltantes" in sys_lower
    assert "campos internos" in sys_lower
    assert "en el período consultado" in sys_lower


def test_system_prompt_rechaza_modificaciones_y_permite_consultas(db_session):
    provider = ProveedorSimulado(
        respuesta="No puedo modificar datos; solo puedo consultar los indicadores del restaurante."
    )
    consultar(
        db_session,
        "Cambia el precio de la hamburguesa a 5",
        "hoy",
        provider=provider,
    )

    sys_lower = provider.llamadas[0]["system_instruction"].lower()

    assert "ejecutar un cambio" in sys_lower
    assert "no puedes ejecutar cambios" in sys_lower
    assert "sin dar sugerencias" in sys_lower
    assert "datos agregados" in sys_lower
    assert "no puedo modificar datos; solo puedo consultar los indicadores del restaurante." in sys_lower
    assert "¿cuántas cancelaciones hubo?" in sys_lower
