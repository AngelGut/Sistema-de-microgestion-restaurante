import { useCallback, useEffect, useState } from 'react';
import { listarCuentasAbiertas } from '../services/cuentaService';
import { useWebSocket } from './useWebSocket';

const EVENTOS_RELEVANTES = ['cuenta_creada', 'cuenta_cerrada'];

/**
 * Todas las cuentas abiertas del sistema (de cualquier mesa).
 * Alimenta el panel de "Cuentas Activas" y el cálculo de tiempo-ocupada por mesa.
 */
export function useCuentasAbiertas() {
  const [cuentas, setCuentas] = useState([]);
  const [loading, setLoading] = useState(true);

  const cargarCuentas = useCallback(async () => {
    try {
      const data = await listarCuentasAbiertas();
      setCuentas(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    cargarCuentas();
  }, [cargarCuentas]);

  useWebSocket((mensaje) => {
    if (EVENTOS_RELEVANTES.includes(mensaje.tipo)) {
      cargarCuentas();
    }
  });

  return { cuentas, loading, recargar: cargarCuentas };
}
