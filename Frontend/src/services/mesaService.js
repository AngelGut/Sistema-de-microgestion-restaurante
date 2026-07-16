import api from './api';

export async function listarMesas() {
  const { data } = await api.get('/mesas');
  return data;
}

export async function obtenerMesa(mesaId) {
  const { data } = await api.get(`/mesas/${mesaId}`);
  return data;
}

export async function obtenerCuentasMesa(mesaId) {
  const { data } = await api.get(`/mesas/${mesaId}/cuentas`);
  return data;
}
