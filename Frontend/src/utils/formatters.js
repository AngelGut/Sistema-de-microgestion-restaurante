export function formatPrecio(valor) {
  const numero = Number(valor) || 0;
  return `$${numero.toFixed(2)}`;
}

/**
 * El backend serializa fechas con `datetime.utcnow()`, que produce un ISO
 * string "naive" (sin sufijo Z ni offset), ej. "2026-07-16T19:46:00". Sin
 * esto, `new Date(...)` lo interpreta como hora LOCAL del navegador en vez
 * de UTC, desfasando el cálculo por el huso horario local (ej. -4h en
 * Venezuela) — causaba timers negativos/gigantes en cocina y mesas.
 */
export function parseFechaUTC(fechaISO) {
  const tieneZona = /[zZ]|[+-]\d{2}:\d{2}$/.test(fechaISO);
  return new Date(tieneZona ? fechaISO : `${fechaISO}Z`);
}

export function formatHora(fechaISO) {
  if (!fechaISO) return '';
  return parseFechaUTC(fechaISO).toLocaleTimeString('es', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function formatFechaHora(fechaISO) {
  if (!fechaISO) return '';
  return parseFechaUTC(fechaISO).toLocaleString('es', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function minutosDesde(fechaISO) {
  if (!fechaISO) return 0;
  return Math.floor((Date.now() - parseFechaUTC(fechaISO).getTime()) / 60000);
}

export function formatEstadoPedido(estado) {
  const nombres = {
    espera: 'En espera',
    en_proceso: 'En proceso',
    entregado: 'Entregado',
    cancelado: 'Cancelado',
    devuelto: 'Devuelto',
  };
  return nombres[estado] || estado;
}

export function formatRol(rol) {
  const nombres = {
    mesero: 'Mesero',
    cocinero: 'Cocinero',
    admin: 'Administrador',
  };
  return nombres[rol] || rol;
}

/**
 * El backend guarda los adicionales pagados dentro del mismo JSON de
 * especificaciones, bajo la clave especial "_adicionales" (lista de
 * strings), junto a los ingredientes gratis marcados (booleanos). Esto
 * separa ambos grupos para poder mostrarlos con su propio color:
 * ingredientes = quitar algo (rojo), adicionales = sumar algo (verde).
 */
export function separarEspecificaciones(especificaciones) {
  const {
    _adicionales,
    _motivo_devolucion: motivoDevolucion,
    ...resto
  } = especificaciones || {};
  const ingredientes = Object.entries(resto)
    .filter(([, activo]) => activo)
    .map(([nombre]) => nombre);
  return {
    ingredientes,
    adicionales: _adicionales || [],
    motivoDevolucion: motivoDevolucion || null,
  };
}
