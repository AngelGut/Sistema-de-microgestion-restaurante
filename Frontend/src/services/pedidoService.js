import api from './api';

export async function crearPedido({
  cuentaId,
  productoId,
  cantidad,
  especificaciones,
  adicionalesIds,
}) {
  const { data } = await api.post('/pedidos', {
    cuenta_id: cuentaId,
    producto_id: productoId,
    cantidad,
    especificaciones,
    adicionales_ids: adicionalesIds,
  });
  return data;
}

export async function listarPedidosPorEstado(estados) {
  const estadoParam = Array.isArray(estados) ? estados.join(',') : estados;
  const { data } = await api.get('/pedidos', { params: { estado: estadoParam } });
  return data;
}

export async function cambiarEstadoPedido(pedidoId, estado) {
  const { data } = await api.put(`/pedidos/${pedidoId}`, { estado });
  return data;
}

export async function editarPedido(pedidoId, { cantidad, especificaciones, adicionalesIds }) {
  const { data } = await api.put(`/pedidos/${pedidoId}/editar`, {
    cantidad,
    especificaciones,
    adicionales_ids: adicionalesIds,
  });
  return data;
}

export async function cancelarPedido(pedidoId, motivo, usuarioId) {
  const { data } = await api.delete(`/pedidos/${pedidoId}`, {
    data: { motivo, usuario_id: usuarioId },
  });
  return data;
}

export async function devolverPedido(pedidoId, motivo) {
  const { data } = await api.post(`/pedidos/${pedidoId}/devolver`, {
    motivo,
  });
  return data;
}
