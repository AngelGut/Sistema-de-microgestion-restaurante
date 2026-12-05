import { Navigate, Route, Routes } from 'react-router-dom';
import { AdminLayout } from '../Layout/AdminLayout';
import { AppProvider } from '../../context/AppContext';
import { MesasRoutes } from '../Tablet/MesasRoutes';
import { ReportesView } from './ReportesView';
import { MenuManager } from './MenuManager';
import { ProductoFormPage } from './ProductoFormPage';
import { UsuariosView } from './UsuariosView';
import { FichaEmpleado } from './FichaEmpleado';
import { ConfiguracionView } from './ConfiguracionView';
import { CuadreCaja } from './CuadreCaja';
import { HistorialCaja } from './HistorialCaja';
import { HistorialVentas } from './HistorialVentas';
import { AsistenteView } from './AsistenteView';

import { useAuth } from '../../hooks/useAuth';

function AdminOnlyRoute({ children }) {
  const { role } = useAuth();
  const currentRole = role || localStorage.getItem('userRole');
  if (currentRole !== 'admin') {
    return <Navigate to="/dashboard/caja" replace />;
  }
  return children;
}

export function Dashboard() {
  return (
    <AdminLayout>
      <Routes>
        <Route index element={<ReportesView />} />
        <Route
          path="menu"
          element={
            <AdminOnlyRoute>
              <MenuManager />
            </AdminOnlyRoute>
          }
        />
        <Route
          path="menu/nuevo"
          element={
            <AdminOnlyRoute>
              <ProductoFormPage />
            </AdminOnlyRoute>
          }
        />
        <Route
          path="menu/:productoId"
          element={
            <AdminOnlyRoute>
              <ProductoFormPage />
            </AdminOnlyRoute>
          }
        />
        {/* Inventario: módulo adicional que se vende aparte, no incluido en esta entrega */}
        <Route path="inventario" element={<Navigate to="/dashboard" replace />} />
        <Route path="inventario/*" element={<Navigate to="/dashboard" replace />} />
        <Route
          path="mesas/*"
          element={
            <AppProvider>
              <MesasRoutes />
            </AppProvider>
          }
        />
        <Route
          path="usuarios"
          element={
            <AdminOnlyRoute>
              <UsuariosView />
            </AdminOnlyRoute>
          }
        />
        <Route
          path="usuarios/:usuarioId"
          element={
            <AdminOnlyRoute>
              <FichaEmpleado />
            </AdminOnlyRoute>
          }
        />
        <Route path="caja" element={<CuadreCaja />} />
        <Route path="caja/historial" element={<HistorialCaja />} />
        <Route path="ventas" element={<HistorialVentas />} />
        <Route
          path="asistente"
          element={
            <AdminOnlyRoute>
              <AsistenteView />
            </AdminOnlyRoute>
          }
        />
        <Route path="configuracion" element={<ConfiguracionView />} />
      </Routes>
    </AdminLayout>
  );
}

export default Dashboard;
