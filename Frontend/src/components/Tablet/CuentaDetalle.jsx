import { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { obtenerCuenta } from '../../services/cuentaService';
import {
  cambiarEstadoPedido,
  cancelarPedido,
  editarPedido,
  devolverPedido,
} from '../../services/pedidoService';
import { useWebSocket } from '../../hooks/useWebSocket';
import { useAuth } from '../../hooks/useAuth';
import { useMesasBasePath } from '../../hooks/useMesasBasePath';
import { Loading } from '../Common/Loading';
import { Modal } from '../Common/Modal';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { ProductoDetail } from './ProductoDetail';
import { formatPrecio, formatEstadoPedido, separarEspecificaciones } from '../../utils/formatters';
import { validarMotivoCancelacion } from '../../utils/validators';
import { ESTADOS_PEDIDO } from '../../utils/constants';

const EVENTOS_RELEVANTES = [
  'pedido_creado',
  'pedido_actualizado',
  'pedido_cancelado',
  'pedido_editado',
];

const BADGE_ESTILOS = {
  espera: 'bg-secondary-container text-on-secondary-container',
  en_proceso: 'bg-primary-container text-on-primary-container',
  entregado: 'bg-[#34A853] text-white',
  cancelado: 'bg-error-container text-on-error-container',
  devuelto: 'bg-[#b3261e] text-white font-bold animate-pulse',
};

function ItemPedido({ pedido, onEntregar, onCancelar, onEditar, onDevolver, onDeshacerEntrega }) {
  const { ingredientes, adicionales } = separarEspecificaciones(pedido.especificaciones);
  const puedeAvanzar =
    pedido.estado === ESTADOS_PEDIDO.ESPERA ||
    pedido.estado === ESTADOS_PEDIDO.EN_PROCESO ||
    pedido.estado === ESTADOS_PEDIDO.DEVUELTO;
  const puedeDevolver = pedido.estado === ESTADOS_PEDIDO.ENTREGADO;

  return (
    <div className="bg-surface-container-lowest border border-outline-variant rounded-xl p-4 flex flex-col gap-3 shadow-sm">
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
        <h3 className="font-inter text-ticket-item text-on-background flex flex-wrap items-center gap-2 break-words">
          {pedido.cantidad}x {pedido.producto}
          {pedido.editado_en && (
            <span
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-secondary-container text-on-secondary-container text-label-md font-inter"
              title="Se corrigió después de enviarse a cocina"
            >
              <Icon name="edit_note" className="text-sm" /> Editado
            </span>
          )}
          {pedido.estado === ESTADOS_PEDIDO.DEVUELTO && (
            <span
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-error text-on-error text-label-md font-inter font-bold"
              title="Pedido devuelto a cocina para rehacerse"
            >
              <Icon name="priority_high" className="text-sm" /> Prioridad Cocina
            </span>
          )}
        </h3>
        <span className="font-inter text-body-lg font-semibold">
          {formatPrecio(pedido.precio_unitario * pedido.cantidad)}
        </span>
      </div>

      {(ingredientes.length > 0 || adicionales.length > 0) && (
        <ul className="space-y-1">
          {ingredientes.map((nombre) => (
            <li key={nombre} className="font-inter text-body-md text-error flex items-center gap-2">
              <Icon name="remove" className="text-sm" /> {nombre}
            </li>
          ))}
          {adicionales.map((nombre) => (
            <li key={nombre} className="font-inter text-body-md text-[#34A853] flex items-center gap-2">
              <Icon name="add" className="text-sm" /> {nombre}
            </li>
          ))}
        </ul>
      )}

      {pedido.especificaciones?._motivo_devolucion && (
        <div className="p-2 rounded bg-error-container/30 border border-error/20 text-error font-inter text-body-sm flex items-center gap-2">
          <Icon name="assignment_return" className="text-base shrink-0" />
          <span><strong>Motivo devolución:</strong> {pedido.especificaciones._motivo_devolucion}</span>
        </div>
      )}

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <span
          className={`inline-flex items-center px-2 py-1 rounded font-inter text-label-md ${
            BADGE_ESTILOS[pedido.estado] || ''
          }`}
        >
          {formatEstadoPedido(pedido.estado)}
        </span>

        <div className="flex flex-wrap gap-2">
          {puedeAvanzar && (
            <>
              <button
                onClick={() => onEditar(pedido)}
                className="px-3 py-2 rounded-lg bg-surface-container-high text-on-surface font-inter text-label-md flex items-center gap-1 active:scale-95"
              >
                <Icon name="edit" className="text-sm" /> Editar
              </button>
              <button
                onClick={() => onEntregar(pedido.id)}
                className="px-3 py-2 rounded-lg bg-primary text-on-primary font-inter text-label-md flex items-center gap-1 active:scale-95"
              >
                <Icon name="check_circle" className="text-sm" /> Entregado
              </button>
              <button
                onClick={() => onCancelar(pedido)}
                className="px-3 py-2 rounded-lg bg-error-container text-error font-inter text-label-md flex items-center gap-1 active:scale-95"
              >
                <Icon name="delete" className="text-sm" /> Cancelar
              </button>
            </>
          )}

          {puedeDevolver && (
            <>
              <button
                onClick={() => onDeshacerEntrega(pedido.id)}
                className="px-3 py-2 rounded-lg bg-surface-container-high text-on-surface font-inter text-label-md flex items-center gap-1 active:scale-95"
                title="Deshacer entregado si se marcó por error y volver a cocina"
              >
                <Icon name="history" className="text-sm" /> Regresar
              </button>
              <button
                onClick={() => onDevolver(pedido)}
                className="px-3 py-2 rounded-lg bg-[#b3261e] text-white font-inter text-label-md flex items-center gap-1 active:scale-95 shadow-sm"
                title="Devolver a cocina con alta prioridad si hubo algún reclamo"
              >
                <Icon name="undo" className="text-sm" /> Devuelto
              </button>
              <button
                onClick={() => onCancelar(pedido)}
                className="px-3 py-2 rounded-lg bg-error-container text-error font-inter text-label-md flex items-center gap-1 active:scale-95"
                title="Cancelar pedido si se marcó entregado por error"
              >
                <Icon name="delete" className="text-sm" /> Cancelar
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export function CuentaDetalle() {
  const { cuentaId } = useParams();
  const navigate = useNavigate();
  const base = useMesasBasePath();
  const { user } = useAuth();
  const { addToast } = useToast();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [pedidoACancelar, setPedidoACancelar] = useState(null);
  const [pedidoAEditar, setPedidoAEditar] = useState(null);
  const [pedidoADevolver, setPedidoADevolver] = useState(null);
  const [motivo, setMotivo] = useState('');
  const [motivoDevolucion, setMotivoDevolucion] = useState('');

  const cargar = useCallback(async () => {
    try {
      const result = await obtenerCuenta(cuentaId);
      setData(result);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar la cuenta', 'error');
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cuentaId]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  useWebSocket((mensaje) => {
    if (EVENTOS_RELEVANTES.includes(mensaje.tipo)) cargar();
  });

  const handleEntregar = async (pedidoId) => {
    try {
      await cambiarEstadoPedido(pedidoId, ESTADOS_PEDIDO.ENTREGADO);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar el pedido', 'error');
    }
  };

  const handleDeshacerEntrega = async (pedidoId) => {
    try {
      await cambiarEstadoPedido(pedidoId, ESTADOS_PEDIDO.EN_PROCESO);
      addToast('Pedido regresado a en proceso', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al regresar el pedido', 'error');
    }
  };

  const handleGuardarEdicion = async ({ cantidad, especificaciones, adicionalesSeleccionados }) => {
    try {
      await editarPedido(pedidoAEditar.id, {
        cantidad,
        especificaciones,
        adicionalesIds: adicionalesSeleccionados.map((a) => a.id),
      });
      addToast('Pedido corregido', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al editar el pedido', 'error');
    }
  };

  const handleConfirmarCancelacion = async (e) => {
    e.preventDefault();
    const error = validarMotivoCancelacion(motivo);
    if (error) {
      addToast(error, 'error');
      return;
    }

    try {
      await cancelarPedido(pedidoACancelar.id, motivo, user?.id);
      setPedidoACancelar(null);
      setMotivo('');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cancelar el pedido', 'error');
    }
  };

  const handleConfirmarDevolucion = async (e) => {
    e.preventDefault();
    const error = validarMotivoCancelacion(motivoDevolucion);
    if (error) {
      addToast(error, 'error');
      return;
    }

    try {
      await devolverPedido(pedidoADevolver.id, motivoDevolucion);
      addToast('Pedido devuelto a cocina con alta prioridad', 'success');
      setPedidoADevolver(null);
      setMotivoDevolucion('');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al devolver el pedido', 'error');
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loading texto="Cargando cuenta..." />
      </div>
    );
  }

  if (!data) return null;

  const { cuenta, pedidos } = data;

  let valoresEdicion = null;
  if (pedidoAEditar) {
    const { ingredientes, adicionales } = separarEspecificaciones(pedidoAEditar.especificaciones);
    valoresEdicion = {
      cantidad: pedidoAEditar.cantidad,
      especificaciones: Object.fromEntries(ingredientes.map((nombre) => [nombre, true])),
      adicionalesNombres: adicionales.map((texto) => texto.replace(/\s*\(\+\$[\d.]+\)$/, '')),
    };
  }

  return (
    <>
      <div className="flex-1 flex flex-col h-full bg-surface">
        <header className="min-h-20 shrink-0 flex flex-col sm:flex-row sm:items-center justify-between gap-3 px-margin-mobile md:px-margin-desktop py-3 border-b border-outline-variant bg-surface/90 backdrop-blur-md">
          <div className="min-w-0">
            <h2 className="font-montserrat text-headline-lg font-extrabold text-on-background">
              Cuenta: {cuenta.nombre_cliente}
            </h2>
            <p className="font-inter text-body-md text-on-surface-variant">
              Mesa {cuenta.mesa_id}
            </p>
          </div>
          <button
            onClick={() => navigate(`${base}/cuenta/${cuentaId}/menu`)}
            className="px-4 md:px-6 h-12 bg-primary hover:bg-primary-container text-on-primary font-inter font-bold rounded-lg flex items-center gap-2 transition-all shadow-md active:scale-95"
          >
            <Icon name="add" /> Añadir Items
          </button>
        </header>

        <div className="flex-1 overflow-y-auto p-margin-mobile md:p-margin-desktop pb-32">
          <div className="max-w-4xl mx-auto flex flex-col gap-4">
            {pedidos.length === 0 ? (
              <p className="font-inter text-body-md text-on-surface-variant text-center mt-8">
                Todavía no hay pedidos en esta cuenta.
              </p>
            ) : (
              pedidos.map((pedido) => (
                <ItemPedido
                  key={pedido.id}
                  pedido={pedido}
                  onEntregar={handleEntregar}
                  onDeshacerEntrega={handleDeshacerEntrega}
                  onCancelar={setPedidoACancelar}
                  onEditar={setPedidoAEditar}
                  onDevolver={setPedidoADevolver}
                />
              ))
            )}
          </div>
        </div>

        <div className="shrink-0 border-t border-outline-variant bg-surface-container-lowest p-margin-mobile md:p-margin-desktop flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="font-inter text-label-md text-on-surface-variant block">Total</span>
            <span className="font-inter text-headline-md text-primary font-bold">
              {formatPrecio(cuenta.total)}
            </span>
          </div>
          <button
            onClick={() => navigate(`${base}/cuenta/${cuentaId}/pagar`)}
            disabled={pedidos.length === 0}
            className="w-full sm:w-auto h-touch-target px-6 bg-primary text-on-primary font-inter text-label-xl rounded-lg shadow-md active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <Icon name="payments" />
            Pagar Cuenta
          </button>
        </div>
      </div>

      <Modal
        isOpen={!!pedidoACancelar}
        onClose={() => setPedidoACancelar(null)}
        title="Cancelar pedido"
      >
        <form onSubmit={handleConfirmarCancelacion} className="flex flex-col gap-3">
          <p className="font-inter text-body-md text-on-surface-variant">
            {pedidoACancelar?.cantidad}x {pedidoACancelar?.producto}
          </p>
          <textarea
            placeholder="Motivo de la cancelación (mínimo 5 caracteres)"
            value={motivo}
            onChange={(e) => setMotivo(e.target.value)}
            className="p-3 border border-outline-variant rounded-lg font-inter text-body-md resize-none"
            rows={3}
          />
          <button
            type="submit"
            className="h-touch-target bg-error text-on-error font-inter text-label-xl rounded-lg"
          >
            Confirmar cancelación
          </button>
        </form>
      </Modal>

      <Modal
        isOpen={!!pedidoADevolver}
        onClose={() => setPedidoADevolver(null)}
        title="Devolver pedido a cocina"
      >
        <form onSubmit={handleConfirmarDevolucion} className="flex flex-col gap-3">
          <p className="font-inter text-body-md text-on-surface-variant">
            {pedidoADevolver?.cantidad}x {pedidoADevolver?.producto}
          </p>
          <div className="p-3 rounded-lg bg-error-container/20 text-error font-inter text-body-sm">
            Este pedido volverá a la pantalla de cocina marcado como <strong>ALTA PRIORIDAD</strong> para que se prepare de inmediato.
          </div>
          <textarea
            placeholder="Motivo de la devolución (ej: Carne fría, término incorrecto... mín 5 caracteres)"
            value={motivoDevolucion}
            onChange={(e) => setMotivoDevolucion(e.target.value)}
            className="p-3 border border-outline-variant rounded-lg font-inter text-body-md resize-none"
            rows={3}
            autoFocus
          />
          <button
            type="submit"
            className="h-touch-target bg-[#b3261e] text-white font-inter text-label-xl rounded-lg shadow-sm"
          >
            Devolver a cocina
          </button>
        </form>
      </Modal>

      <ProductoDetail
        productoId={pedidoAEditar?.producto_id}
        isOpen={!!pedidoAEditar}
        onClose={() => setPedidoAEditar(null)}
        valoresIniciales={valoresEdicion}
        onGuardar={handleGuardarEdicion}
      />
    </>
  );
}

export default CuentaDetalle;
