import api from './api';

export async function listarUnidadesMedida() {
  const { data } = await api.get('/unidades-medida');
  return data;
}

export async function crearUnidadMedida(nombre, abreviatura) {
  const { data } = await api.post('/unidades-medida', { nombre, abreviatura });
  return data;
}

export async function listarInsumos() {
  const { data } = await api.get('/insumos');
  return data;
}

export async function crearInsumo(insumo) {
  const { data } = await api.post('/insumos', insumo);
  return data;
}

export async function actualizarInsumo(insumoId, cambios) {
  const { data } = await api.put(`/insumos/${insumoId}`, cambios);
  return data;
}

export async function cambiarEstadoInsumo(insumoId, activo) {
  const { data } = await api.put(`/insumos/${insumoId}/estado`, { activo });
  return data;
}
