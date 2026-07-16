import { useState } from 'react';
import { useApp } from '../../context/AppContext';
import { crearPedido } from '../../services/pedidoService';
import { Modal } from '../Common/Modal';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';

function precioItem(item) {
  const extras = (item.adicionalesSeleccionados || []).reduce(
    (sum, a) => sum + a.precio_extra,
    0
  );
  return (item.producto.precio + extras) * item.cantidad;
}

export function CarritoView({ cuentaId, isOpen, onClose, onEnviado }) {
  const { carrito, quitarDelCarrito, vaciarCarrito } = useApp();
  const { addToast } = useToast();
  const [enviando, setEnviando] = useState(false);

  const total = carrito.reduce((sum, item) => sum + precioItem(item), 0);

  const handleEnviar = async () => {
    if (carrito.length === 0) return;

    setEnviando(true);
    try {
      for (const item of carrito) {
        await crearPedido({
          cuentaId: Number(cuentaId),
          productoId: item.producto.id,
          cantidad: item.cantidad,
          especificaciones: item.especificaciones,
          adicionalesIds: (item.adicionalesSeleccionados || []).map((a) => a.id),
        });
      }
      vaciarCarrito();
      addToast('Pedido enviado a cocina', 'success');
      onClose();
      onEnviado?.();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al enviar el pedido', 'error');
    } finally {
      setEnviando(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={`Carrito (${carrito.length})`}
      footer={
        carrito.length > 0 && (
          <button
            onClick={handleEnviar}
            disabled={enviando}
            className="w-full h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg flex items-center justify-center gap-2 disabled:opacity-60 active:scale-95"
          >
            <Icon name="send" />
            {enviando ? 'Enviando...' : `Enviar pedido · ${formatPrecio(total)}`}
          </button>
        )
      }
    >
      {carrito.length === 0 ? (
        <p className="font-inter text-body-md text-on-surface-variant text-center">
          El carrito está vacío
        </p>
      ) : (
        <div className="flex flex-col gap-4">
          {carrito.map((item) => (
            <div
              key={item.id}
              className="flex justify-between items-start pb-4 border-b border-outline-variant last:border-0 last:pb-0"
            >
              <div>
                <div className="font-inter text-label-xl">
                  {item.producto.nombre} x{item.cantidad}
                </div>
                {Object.entries(item.especificaciones || {})
                  .filter(([, v]) => v)
                  .map(([nombre]) => (
                    <div
                      key={nombre}
                      className="font-inter text-body-md text-error flex items-center gap-1"
                    >
                      <Icon name="remove" className="text-sm" /> {nombre}
                    </div>
                  ))}
                {(item.adicionalesSeleccionados || []).map((a) => (
                  <div
                    key={a.id}
                    className="font-inter text-body-md text-[#34A853] flex items-center gap-1"
                  >
                    <Icon name="add" className="text-sm" /> {a.nombre} (+
                    {formatPrecio(a.precio_extra)})
                  </div>
                ))}
                <div className="font-inter text-body-lg text-on-surface-variant mt-1">
                  {formatPrecio(precioItem(item))}
                </div>
              </div>
              <button
                onClick={() => quitarDelCarrito(item.id)}
                aria-label="Quitar"
                className="text-error bg-transparent border-none cursor-pointer"
              >
                <Icon name="delete" />
              </button>
            </div>
          ))}
        </div>
      )}
    </Modal>
  );
}

export default CarritoView;
