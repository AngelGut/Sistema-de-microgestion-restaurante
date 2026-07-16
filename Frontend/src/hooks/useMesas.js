import { useCallback, useEffect, useState } from 'react';
import { listarMesas } from '../services/mesaService';
import { useWebSocket } from './useWebSocket';

const EVENTOS_RELEVANTES = ['cuenta_creada', 'cuenta_cerrada'];

export function useMesas() {
  const [mesas, setMesas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const cargarMesas = useCallback(async () => {
    try {
      const data = await listarMesas();
      setMesas(data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error al cargar mesas');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    cargarMesas();
  }, [cargarMesas]);

  useWebSocket((mensaje) => {
    if (EVENTOS_RELEVANTES.includes(mensaje.tipo)) {
      cargarMesas();
    }
  });

  return { mesas, loading, error, recargar: cargarMesas };
}
