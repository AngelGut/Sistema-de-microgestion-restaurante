export function validarUsername(username) {
  if (!username || !username.trim()) return 'Usuario requerido';
  if (username.trim().length < 3) return 'Usuario debe tener al menos 3 caracteres';
  return null;
}

export function validarPassword(password) {
  if (!password) return 'Contraseña requerida';
  if (password.length < 4) return 'Contraseña debe tener al menos 4 caracteres';
  return null;
}

export function validarNombreCliente(nombre) {
  if (!nombre || !nombre.trim()) return 'Nombre requerido';
  if (nombre.trim().length < 2) return 'Nombre debe tener al menos 2 caracteres';
  return null;
}

export function validarMotivoCancelacion(motivo) {
  if (!motivo || motivo.trim().length < 5) {
    return 'El motivo debe tener al menos 5 caracteres';
  }
  return null;
}

export function validarCantidad(cantidad) {
  const num = Number(cantidad);
  if (!Number.isInteger(num) || num <= 0) return 'La cantidad debe ser mayor a 0';
  return null;
}

export function validarPrecio(precio) {
  const num = Number(precio);
  if (Number.isNaN(num) || num <= 0) return 'El precio debe ser mayor a 0';
  return null;
}
