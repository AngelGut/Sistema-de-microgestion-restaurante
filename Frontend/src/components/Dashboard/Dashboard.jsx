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

export function Dashboard() {
  return (
    <AdminLayout>
      <Routes>
        <Route index element={<ReportesView />} />
        <Route path="menu" element={<MenuManager />} />
        <Route path="menu/nuevo" element={<ProductoFormPage />} />
        <Route path="menu/:productoId" element={<ProductoFormPage />} />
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
        <Route path="usuarios" element={<UsuariosView />} />
        <Route path="usuarios/:usuarioId" element={<FichaEmpleado />} />
        <Route path="caja" element={<CuadreCaja />} />
        <Route path="caja/historial" element={<HistorialCaja />} />
        <Route path="ventas" element={<HistorialVentas />} />
        <Route path="configuracion" element={<ConfiguracionView />} />
      </Routes>
    </AdminLayout>
  );
}

export default Dashboard;
