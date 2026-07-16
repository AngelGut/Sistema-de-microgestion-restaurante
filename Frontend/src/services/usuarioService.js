import api from './api';

export async function listarUsuarios() {
  const { data } = await api.get('/usuarios');
  return data;
}

export async function obtenerUsuario(usuarioId) {
  const { data } = await api.get(`/usuarios/${usuarioId}`);
  return data;
}

export async function crearUsuario(usuario) {
  const { data } = await api.post('/usuarios', usuario);
  return data;
}

export async function actualizarUsuario(usuarioId, cambios) {
  const { data } = await api.put(`/usuarios/${usuarioId}`, cambios);
  return data;
}

export async function cambiarEstadoUsuario(usuarioId, activo) {
  const { data } = await api.put(`/usuarios/${usuarioId}/estado`, { activo });
  return data;
}
