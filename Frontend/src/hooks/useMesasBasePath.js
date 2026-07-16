import { useLocation } from 'react-router-dom';

/**
 * El flujo de Mesas/Cuenta/Menú/Pago se monta en dos lugares distintos:
 * /tablet (mesero, con TabletLayout) y /dashboard/mesas (admin, con
 * AdminLayout) — mismos componentes, dos instancias separadas. Esto resuelve
 * a qué base construir las rutas internas según dónde esté montado.
 */
export function useMesasBasePath() {
  const location = useLocation();
  return location.pathname.startsWith('/dashboard') ? '/dashboard/mesas' : '/tablet';
}
