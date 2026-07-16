import { Route, Routes } from 'react-router-dom';
import { MesasScreen } from './MesasScreen';
import { CuentaScreen } from './CuentaScreen';
import { CuentaDetalle } from './CuentaDetalle';
import { MenuScreen } from './MenuScreen';
import { PagoScreen } from './PagoScreen';

/**
 * Árbol de rutas del flujo Mesas → Cuenta → Menú → Pago.
 * Se monta en dos lugares (ver useMesasBasePath): /tablet/* (mesero) y
 * /dashboard/mesas/* (admin), cada uno con su propio layout envolvente.
 */
export function MesasRoutes() {
  return (
    <Routes>
      <Route index element={<MesasScreen />} />
      <Route path="mesa/:mesaId" element={<CuentaScreen />} />
      <Route path="cuenta/:cuentaId" element={<CuentaDetalle />} />
      <Route path="cuenta/:cuentaId/menu" element={<MenuScreen />} />
      <Route path="cuenta/:cuentaId/pagar" element={<PagoScreen />} />
    </Routes>
  );
}

export default MesasRoutes;
