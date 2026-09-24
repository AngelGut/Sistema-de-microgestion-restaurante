import { formatPrecio, formatEstadoPedido, formatRol, parseFechaUTC } from '../utils/formatters';
import {
  validarUsername,
  validarPassword,
  validarNombreCliente,
  validarMotivoCancelacion,
  validarCantidad,
  validarPrecio,
} from '../utils/validators';

describe('Utilidades de Formato (formatters.js)', () => {
  test('formatPrecio formatea números a moneda con 2 decimales', () => {
    expect(formatPrecio(10)).toBe('$10.00');
    expect(formatPrecio(12.5)).toBe('$12.50');
    expect(formatPrecio(0)).toBe('$0.00');
    expect(formatPrecio(null)).toBe('$0.00');
    expect(formatPrecio('15.75')).toBe('$15.75');
  });

  test('formatEstadoPedido mapea estados a textos legibles', () => {
    expect(formatEstadoPedido('espera')).toBe('En espera');
    expect(formatEstadoPedido('en_proceso')).toBe('En proceso');
    expect(formatEstadoPedido('entregado')).toBe('Entregado');
    expect(formatEstadoPedido('cancelado')).toBe('Cancelado');
    expect(formatEstadoPedido('devuelto')).toBe('Devuelto');
    expect(formatEstadoPedido('desconocido')).toBe('desconocido');
  });

  test('formatRol formatea roles de usuario', () => {
    expect(formatRol('mesero')).toBe('Mesero');
    expect(formatRol('cocinero')).toBe('Cocinero');
    expect(formatRol('admin')).toBe('Administrador');
  });

  test('parseFechaUTC parsea fechas correctamente sin desfase', () => {
    const fecha = parseFechaUTC('2026-07-16T19:46:00');
    expect(fecha).toBeInstanceOf(Date);
    expect(isNaN(fecha.getTime())).toBe(false);
  });
});

describe('Validadores de Entrada (validators.js)', () => {
  test('validarUsername verifica presencia y longitud mínima', () => {
    expect(validarUsername('')).toBe('Usuario requerido');
    expect(validarUsername('ab')).toBe('Usuario debe tener al menos 3 caracteres');
    expect(validarUsername('mesero1')).toBeNull();
  });

  test('validarPassword verifica longitud', () => {
    expect(validarPassword('')).toBe('Contraseña requerida');
    expect(validarPassword('123')).toBe('Contraseña debe tener al menos 4 caracteres');
    expect(validarPassword('1234')).toBeNull();
  });

  test('validarNombreCliente comprueba longitud de nombre', () => {
    expect(validarNombreCliente('')).toBe('Nombre requerido');
    expect(validarNombreCliente('a')).toBe('Nombre debe tener al menos 2 caracteres');
    expect(validarNombreCliente('Lucas')).toBeNull();
  });

  test('validarMotivoCancelacion exige al menos 5 caracteres', () => {
    expect(validarMotivoCancelacion('')).toBe('El motivo debe tener al menos 5 caracteres');
    expect(validarMotivoCancelacion('hola')).toBe('El motivo debe tener al menos 5 caracteres');
    expect(validarMotivoCancelacion('Error de cliente')).toBeNull();
  });

  test('validarCantidad y validarPrecio validan valores positivos', () => {
    expect(validarCantidad(0)).toBe('La cantidad debe ser mayor a 0');
    expect(validarCantidad(-1)).toBe('La cantidad debe ser mayor a 0');
    expect(validarCantidad(3)).toBeNull();

    expect(validarPrecio(0)).toBe('El precio debe ser mayor a 0');
    expect(validarPrecio(-5)).toBe('El precio debe ser mayor a 0');
    expect(validarPrecio(10.5)).toBeNull();
  });
});
