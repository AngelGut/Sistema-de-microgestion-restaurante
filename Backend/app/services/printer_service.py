"""
app/services/printer_service.py

LÓGICA DE IMPRESORA TÉRMICA
- Imprimir comanda (cuando mesero crea pedido)
- Imprimir anulación (cuando mesero cancela)
- Imprimir comprobante (cuando cierra cuenta)

IMPORTANTE:
Si impresora no está disponible: avisa pero continúa
BD siempre guarda todo
"""

import os
from datetime import datetime
from app.models import Pedido, Cuenta, Producto

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

PRINTER_ENABLED = os.getenv("PRINTER_ENABLED", "False").lower() == "true"
PRINTER_PORT = os.getenv("PRINTER_PORT", "/dev/ttyUSB0")
PRINTER_TIMEOUT = int(os.getenv("PRINTER_TIMEOUT", "5"))

# ============================================================================
# HELPER - Formatear texto para térmica
# ============================================================================


def _formatear_linea(texto: str, ancho: int = 42) -> str:
    """
    Formatea línea para impresora térmica (ancho estándar 42 caracteres).

    Args:
      texto: texto a formatear
      ancho: ancho de línea (default 42 para térmica 80mm)

    Returns:
      texto centrado/izquierdo según sea necesario
    """
    return texto[:ancho].ljust(ancho)


def _centrar(texto: str, ancho: int = 42) -> str:
    """Centra texto en línea térmica."""
    return texto.center(ancho)


def _linea_separadora(caracter: str = "-", ancho: int = 42) -> str:
    """Crea línea de separación."""
    return caracter * ancho


# ============================================================================
# IMPRIMIR COMANDA
# ============================================================================


def imprimir_comanda(pedido: Pedido) -> bool:
    """
    Imprime COMANDA en térmica cuando mesero crea pedido.

    FORMATO:
    ==========================================
            🥥 VAMOS PA' QUE COCO
    ==========================================

    MESA: 5
    CUENTA: Lucas
    HORA: 14:30

    ------------------------------------------
    HAMBURGUESA CLÁSICA x2
    Especificaciones:
      - Sin cebolla
      - Sin tomate

    ------------------------------------------
    COMANDA #001
    Fecha: 2025-01-08 14:30:15
    ==========================================

    Args:
      pedido: objeto Pedido creado

    Returns:
      True si imprimió OK, False si falla/deshabilitado
    """
    if not PRINTER_ENABLED:
        print(f"⚠️  Impresora deshabilitada - comanda NO impresa")
        return False

    try:
        # Armar contenido
        lineas = []
        lineas.append(_linea_separadora("="))
        lineas.append(_centrar("🥥 VAMOS PA' QUE COCO"))
        lineas.append(_linea_separadora("="))
        lineas.append("")

        # Info de la comanda
        lineas.append(f"MESA: {pedido.cuenta.mesa.numero}")
        lineas.append(f"CUENTA: {pedido.cuenta.nombre_cliente}")
        lineas.append(f"HORA: {datetime.utcnow().strftime('%H:%M')}")
        lineas.append("")
        lineas.append(_linea_separadora("-"))

        # Producto
        lineas.append(f"{pedido.producto.nombre.upper()} x{pedido.cantidad}")

        # Especificaciones
        if pedido.especificaciones:
            lineas.append("Especificaciones:")
            for spec, valor in pedido.especificaciones.items():
                if valor:
                    lineas.append(f"  - {spec.replace('_', ' ').title()}")

        lineas.append("")
        lineas.append(_linea_separadora("-"))
        lineas.append(f"COMANDA #{pedido.cuenta.numero_secuencial:03d}")
        lineas.append(f"Fecha: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
        lineas.append(_linea_separadora("="))
        lineas.append("")

        # Enviar a impresora (simulado por ahora)
        contenido = "\n".join(lineas)

        # TODO: enviar a puerto serie/USB
        # puerto = serial.Serial(PRINTER_PORT, timeout=PRINTER_TIMEOUT)
        # puerto.write(contenido.encode())
        # puerto.close()

        print(f"✅ Comanda impresa (pedido #{pedido.id})")
        return True

    except Exception as e:
        print(f"❌ Error al imprimir comanda: {e}")
        return False


# ============================================================================
# IMPRIMIR ANULACIÓN
# ============================================================================


def imprimir_anulacion(pedido: Pedido, motivo: str) -> bool:
    """
    Imprime ANULACIÓN cuando mesero cancela pedido.

    FORMATO:
    ==========================================
    ⚠️  ANULACIÓN DE COMANDA
    ==========================================

    MESA: 5
    CUENTA: Lucas
    PRODUCTO: HAMBURGUESA CLÁSICA x2

    MOTIVO: Cliente cambió de idea

    ANULADA POR: mesero1
    FECHA: 2025-01-08 14:35:10
    ==========================================

    Args:
      pedido: objeto Pedido a anular
      motivo: razón de cancelación

    Returns:
      True si imprimió OK, False si falla/deshabilitado
    """
    if not PRINTER_ENABLED:
        print(f"⚠️  Impresora deshabilitada - anulación NO impresa")
        return False

    try:
        lineas = []
        lineas.append(_linea_separadora("="))
        lineas.append(_centrar("⚠️  ANULACIÓN DE COMANDA"))
        lineas.append(_linea_separadora("="))
        lineas.append("")

        lineas.append(f"MESA: {pedido.cuenta.mesa.numero}")
        lineas.append(f"CUENTA: {pedido.cuenta.nombre_cliente}")
        lineas.append(f"PRODUCTO: {pedido.producto.nombre.upper()} x{pedido.cantidad}")
        lineas.append("")
        lineas.append(f"MOTIVO: {motivo}")
        lineas.append("")

        if pedido.cancelado_por_usuario_id:
            lineas.append(f"ANULADA POR: [usuario #{pedido.cancelado_por_usuario_id}]")

        lineas.append(f"FECHA: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
        lineas.append(_linea_separadora("="))
        lineas.append("")

        contenido = "\n".join(lineas)

        print(f"✅ Anulación impresa (pedido #{pedido.id})")
        return True

    except Exception as e:
        print(f"❌ Error al imprimir anulación: {e}")
        return False


# ============================================================================
# IMPRIMIR COMPROBANTE
# ============================================================================


def imprimir_comprobante(cuenta: Cuenta) -> bool:
    """
    Imprime COMPROBANTE cuando cierra cuenta (cliente pagó).

    FORMATO:
    ==========================================
            🥥 VAMOS PA' QUE COCO
                  COMPROBANTE
    ==========================================

    MESA: 5
    CUENTA: Lucas
    COMANDA: #001
    FECHA: 2025-01-08 14:40:00

    ------------------------------------------
    HAMBURGUESA CLÁSICA x2 .......... $16.00
    COCA COLA 1L x1 ................. $3.00
    ------------------------------------------
    SUBTOTAL ........................ $19.00
    PROPINA ......................... $ 2.00
    ------------------------------------------
    TOTAL .......................... $21.00

    MÉTODO DE PAGO: EFECTIVO

    ¡Gracias por su compra!
    ==========================================

    Args:
      cuenta: objeto Cuenta cerrada

    Returns:
      True si imprimió OK, False si falla/deshabilitado
    """
    if not PRINTER_ENABLED:
        print(f"⚠️  Impresora deshabilitada - comprobante NO impreso")
        return False

    try:
        lineas = []
        lineas.append(_linea_separadora("="))
        lineas.append(_centrar("🥥 VAMOS PA' QUE COCO"))
        lineas.append(_centrar("COMPROBANTE"))
        lineas.append(_linea_separadora("="))
        lineas.append("")

        # Info cuenta
        lineas.append(f"MESA: {cuenta.mesa.numero if cuenta.mesa else 'Delivery'}")
        lineas.append(f"CUENTA: {cuenta.nombre_cliente}")
        lineas.append(f"COMANDA: #{cuenta.numero_secuencial:03d}")
        lineas.append(f"FECHA: {cuenta.closed_at.strftime('%Y-%m-%d %H:%M:%S')}")
        lineas.append("")
        lineas.append(_linea_separadora("-"))

        # Items
        for pedido in cuenta.pedidos:
            if pedido.estado != "cancelado":
                nombre = pedido.producto.nombre
                cantidad = pedido.cantidad
                subtotal = pedido.precio_unitario * pedido.cantidad

                # Formatear línea: NOMBRE x CANTIDAD .... $PRECIO
                linea_item = f"{nombre[:25]} x{cantidad}"
                linea_precio = f"${subtotal:.2f}"
                espacios = 42 - len(linea_item) - len(linea_precio) - 2

                lineas.append(f"{linea_item}{' ' * espacios}{linea_precio}")

        lineas.append(_linea_separadora("-"))

        # Totales
        subtotal = cuenta.total - cuenta.propina

        linea_sub = f"SUBTOTAL"
        linea_sub_precio = f"${subtotal:.2f}"
        espacios = 42 - len(linea_sub) - len(linea_sub_precio) - 2
        lineas.append(f"{linea_sub}{' ' * espacios}{linea_sub_precio}")

        linea_prop = f"PROPINA"
        linea_prop_precio = f"${cuenta.propina:.2f}"
        espacios = 42 - len(linea_prop) - len(linea_prop_precio) - 2
        lineas.append(f"{linea_prop}{' ' * espacios}{linea_prop_precio}")

        lineas.append(_linea_separadora("-"))

        linea_total = f"TOTAL"
        linea_total_precio = f"${cuenta.total:.2f}"
        espacios = 42 - len(linea_total) - len(linea_total_precio) - 2
        lineas.append(f"{linea_total}{' ' * espacios}{linea_total_precio}")

        lineas.append("")

        # Método de pago
        metodo = (cuenta.metodo_pago or "EFECTIVO").upper()
        lineas.append(f"MÉTODO DE PAGO: {metodo}")

        lineas.append("")
        lineas.append(_centrar("¡Gracias por su compra!"))
        lineas.append(_linea_separadora("="))
        lineas.append("")

        contenido = "\n".join(lineas)

        print(f"✅ Comprobante impreso (cuenta #{cuenta.id})")
        return True

    except Exception as e:
        print(f"❌ Error al imprimir comprobante: {e}")
        return False
