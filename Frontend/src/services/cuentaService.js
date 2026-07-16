import api from './api';

export async function listarCuentasAbiertas() {
  const { data } = await api.get('/cuentas', { params: { estado: 'abierta' } });
  return data;
}

export async function listarCuentasCerradas() {
  const { data } = await api.get('/cuentas', { params: { estado: 'cerrada' } });
  return data;
}

export async function actualizarCuenta(cuentaId, nombreCliente) {
  const { data } = await api.put(`/cuentas/${cuentaId}`, { nombre_cliente: nombreCliente });
  return data;
}

export async function crearCuenta(mesaId, nombreCliente) {
  const { data } = await api.post('/cuentas', {
    mesa_id: mesaId,
    nombre_cliente: nombreCliente,
  });
  return data;
}

export async function obtenerCuenta(cuentaId) {
  const { data } = await api.get(`/cuentas/${cuentaId}`);
  return data;
}

export async function cerrarCuenta(cuentaId, metodoPago = 'efectivo', propina = 0) {
  const { data } = await api.post(`/cuentas/${cuentaId}/cerrar`, {
    metodo_pago: metodoPago,
    propina,
  });
  return data;
}
