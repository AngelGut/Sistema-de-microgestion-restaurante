import { useCallback, useEffect, useState } from 'react';
import {
  listarPedidosPorEstado,
  cambiarEstadoPedido,
  cancelarPedido,
} from '../services/pedidoService';
import { useWebSocket } from './useWebSocket';

const EVENTOS_RELEVANTES = [
  'pedido_creado',
  'pedido_actualizado',
  'pedido_cancelado',
  'pedido_editado',
];

export function usePedidos(estados) {
  const [pedidos, setPedidos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const cargarPedidos = useCallback(async () => {
    try {
      const data = await listarPedidosPorEstado(estados);
      setPedidos(data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error al cargar pedidos');
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [Array.isArray(estados) ? estados.join(',') : estados]);

  useEffect(() => {
    cargarPedidos();
  }, [cargarPedidos]);

  useWebSocket((mensaje) => {
    if (EVENTOS_RELEVANTES.includes(mensaje.tipo)) {
      cargarPedidos();
    }
  });

  const marcarEnProceso = (pedidoId) => cambiarEstadoPedido(pedidoId, 'en_proceso');
  const marcarEntregado = (pedidoId) => cambiarEstadoPedido(pedidoId, 'entregado');
  const cancelar = (pedidoId, motivo, usuarioId) =>
    cancelarPedido(pedidoId, motivo, usuarioId);

  return {
    pedidos,
    loading,
    error,
    recargar: cargarPedidos,
    marcarEnProceso,
    marcarEntregado,
    cancelar,
  };
}
