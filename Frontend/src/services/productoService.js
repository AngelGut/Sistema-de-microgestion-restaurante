import api from './api';

export async function listarProductos() {
  const { data } = await api.get('/productos');
  return data;
}

export async function listarTodosProductos() {
  const { data } = await api.get('/productos/todos');
  return data;
}

export async function obtenerProducto(productoId) {
  const { data } = await api.get(`/productos/${productoId}`);
  return data;
}

export async function listarCategorias() {
  const { data } = await api.get('/categorias');
  return data;
}

export async function obtenerProductosCategoria(categoriaId) {
  const { data } = await api.get(`/categorias/${categoriaId}/productos`);
  return data;
}

// --- Admin ---

export async function crearProducto(producto) {
  const { data } = await api.post('/productos', producto);
  return data;
}

export async function actualizarProducto(productoId, cambios) {
  const { data } = await api.put(`/productos/${productoId}`, cambios);
  return data;
}

export async function desactivarProducto(productoId) {
  const { data } = await api.delete(`/productos/${productoId}`);
  return data;
}

export async function activarProducto(productoId) {
  const { data } = await api.post(`/productos/${productoId}/activar`);
  return data;
}

export async function crearCategoria(categoria) {
  const { data } = await api.post('/categorias', categoria);
  return data;
}

export async function actualizarCategoria(categoriaId, cambios) {
  const { data } = await api.put(`/categorias/${categoriaId}`, cambios);
  return data;
}

export async function eliminarCategoria(categoriaId) {
  await api.delete(`/categorias/${categoriaId}`);
}

export async function agregarIngrediente(productoId, nombre) {
  const { data } = await api.post(`/productos/${productoId}/ingredientes`, { nombre });
  return data;
}

export async function eliminarIngrediente(ingredienteId) {
  await api.delete(`/ingredientes/${ingredienteId}`);
}

export async function listarCatalogoIngredientes() {
  const { data } = await api.get('/ingredientes/catalogo');
  return data;
}

export async function agregarAdicional(productoId, nombre, precioExtra) {
  const { data } = await api.post(`/productos/${productoId}/adicionales`, {
    nombre,
    precio_extra: precioExtra,
  });
  return data;
}

export async function eliminarAdicional(adicionalId) {
  await api.delete(`/adicionales/${adicionalId}`);
}

export async function listarCatalogoAdicionales() {
  const { data } = await api.get('/adicionales/catalogo');
  return data;
}

export async function subirFotoProducto(productoId, file) {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post(`/productos/${productoId}/foto`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}
