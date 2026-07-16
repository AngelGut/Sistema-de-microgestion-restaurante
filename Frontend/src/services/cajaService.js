import api from './api';

export async function obtenerTotalesPendientes() {
  const { data } = await api.get('/caja/pendiente');
  return data;
}

export async function cerrarCaja() {
  const { data } = await api.post('/caja/cerrar');
  return data;
}

export async function listarHistorialCaja() {
  const { data } = await api.get('/caja/historial');
  return data;
}
