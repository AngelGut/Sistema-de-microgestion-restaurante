import api from './api';

export async function obtenerResumen(periodo = 'hoy') {
  const { data } = await api.get('/dashboard/resumen', { params: { periodo } });
  return data;
}

export async function obtenerTopProductos() {
  const { data } = await api.get('/dashboard/top-productos');
  return data;
}

export async function obtenerCancelaciones() {
  const { data } = await api.get('/dashboard/cancelaciones');
  return data;
}

export async function obtenerTendenciaVentas() {
  const { data } = await api.get('/dashboard/tendencia-ventas');
  return data;
}

export async function obtenerActividadReciente() {
  const { data } = await api.get('/dashboard/actividad-reciente');
  return data;
}
