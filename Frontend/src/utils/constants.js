export const ROLES = {
  MESERO: 'mesero',
  COCINERO: 'cocinero',
  ADMIN: 'admin',
  CAJERO: 'cajero',
};

export const ESTADOS_PEDIDO = {
  ESPERA: 'espera',
  EN_PROCESO: 'en_proceso',
  ENTREGADO: 'entregado',
  CANCELADO: 'cancelado',
  DEVUELTO: 'devuelto',
};

export const ESTADOS_MESA = {
  DISPONIBLE: 'disponible',
  OCUPADA: 'ocupada',
  MANTENIMIENTO: 'mantenimiento',
};

export const ESTADOS_CUENTA = {
  ABIERTA: 'abierta',
  PAGANDO: 'pagando',
  CERRADA: 'cerrada',
};

export const METODOS_PAGO = {
  EFECTIVO: 'efectivo',
  TARJETA: 'tarjeta',
  TRANSFERENCIA: 'transferencia',
};

export const RUTAS_POR_ROL = {
  [ROLES.MESERO]: '/tablet',
  [ROLES.COCINERO]: '/kitchen',
  [ROLES.ADMIN]: '/dashboard',
  [ROLES.CAJERO]: '/dashboard/caja',
};
