import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { useSidebarCollapsed } from '../../hooks/useSidebarCollapsed';
import { Icon } from '../Common/Icon';
import { SidebarNavItem } from './SidebarNavItem';

// Inventario es un módulo add-on que se vende aparte: no se lista aquí a
// propósito (ver CONTEXTO.md para reactivarlo).
const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: 'dashboard', end: true },
  { to: '/dashboard/menu', label: 'Menú', icon: 'restaurant' },
  { to: '/dashboard/mesas', label: 'Mesas', icon: 'table_restaurant' },
  { to: '/dashboard/usuarios', label: 'Personal', icon: 'groups' },
  { to: '/dashboard/caja', label: 'Caja', icon: 'point_of_sale' },
  { to: '/dashboard/ventas', label: 'Historial Ventas', icon: 'receipt_long' },
  { to: '/dashboard/configuracion', label: 'Ajustes', icon: 'settings' },
];

export function AdminLayout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, toggleCollapsed] = useSidebarCollapsed();

  // El flujo de Mesas reusa las mismas pantallas que /tablet, que están
  // pensadas para un contenedor de altura fija con scroll interno propio
  // (no la página completa con padding como el resto del panel admin).
  const esMesas = location.pathname.startsWith('/dashboard/mesas');

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen w-full bg-surface-bright">
      {/* Sidebar */}
      <aside
        className={`bg-surface-container-low border-r border-outline-variant h-screen fixed left-0 top-0 hidden md:flex flex-col z-50 transition-all ${
          collapsed ? 'w-20' : 'w-64'
        }`}
      >
        <div className="flex flex-col h-full py-6">
          <div className={`px-4 mb-8 flex items-center gap-2 ${collapsed ? 'justify-center' : 'justify-between px-6'}`}>
            {!collapsed && (
              <div>
                <h1 className="font-montserrat text-headline-lg font-black text-primary leading-tight">
                  Vamos pa'
                  <br />
                  que coco
                </h1>
                <p className="font-inter text-label-md text-on-surface-variant mt-1">
                  Gestión de Restaurante
                </p>
              </div>
            )}
            <button
              onClick={toggleCollapsed}
              aria-label={collapsed ? 'Expandir menú' : 'Contraer menú'}
              className="p-2 shrink-0 text-on-surface-variant hover:bg-surface-container-high rounded-full transition-colors bg-transparent border-none cursor-pointer"
            >
              <Icon name={collapsed ? 'chevron_right' : 'chevron_left'} />
            </button>
          </div>

          <nav className="flex-1 flex flex-col gap-2 overflow-y-auto">
            {NAV_ITEMS.filter((item) => {
              // Si el usuario es cajero, no ve 'Menú' ni 'Personal'
              if (user?.rol === 'cajero' || (!user?.rol && localStorage.getItem('userRole') === 'cajero')) {
                if (item.to === '/dashboard/menu' || item.to === '/dashboard/usuarios') {
                  return false;
                }
              }
              return true;
            }).map((item) => (
              <SidebarNavItem key={item.to} {...item} collapsed={collapsed} />
            ))}
          </nav>

          <div className="mt-auto px-2 pt-6">
            <button
              onClick={handleLogout}
              title={collapsed ? 'Cerrar Sesión' : undefined}
              className={`flex items-center gap-3 w-full text-on-surface-variant px-4 py-3 hover:bg-surface-container-high transition-colors rounded-xl font-inter text-label-md bg-transparent border-none cursor-pointer ${
                collapsed ? 'justify-center px-0' : ''
              }`}
            >
              <Icon name="logout" />
              {!collapsed && 'Cerrar Sesión'}
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <div
        className={`flex-1 flex flex-col w-full h-screen bg-surface-bright relative transition-all ${
          esMesas ? 'overflow-hidden' : 'overflow-y-auto'
        } ${collapsed ? 'md:ml-20' : 'md:ml-64'}`}
      >
        <header className="bg-surface text-primary shadow-sm w-full h-16 sticky top-0 z-40">
          <div className="flex justify-between items-center gap-3 px-margin-mobile md:px-margin-desktop 2xl:px-10 w-full h-full">
            <div className="flex min-w-0 items-center gap-3">
              <button
                onClick={() => navigate(-1)}
                aria-label="Volver"
                className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-surface-container-high transition-colors text-on-surface-variant bg-transparent border-none cursor-pointer"
              >
                <Icon name="arrow_back" />
              </button>
              <h2 className="truncate font-montserrat text-headline-md font-bold text-primary md:hidden">
                Vamos pa' que coco
              </h2>
            </div>
            <div className="flex shrink-0 items-center gap-4">
              <div className="hidden md:flex flex-col items-end mr-2">
                <span className="font-inter text-label-md text-on-surface">{user?.nombre}</span>
                <span className="font-inter text-[12px] text-primary">Conectado</span>
              </div>
              <div className="w-9 h-9 rounded-full bg-primary text-on-primary flex items-center justify-center font-inter text-label-md">
                {user?.nombre?.[0]?.toUpperCase() || 'A'}
              </div>
            </div>
          </div>
        </header>

        <main
          className={
            esMesas
              ? 'flex-1 flex flex-col md:flex-row overflow-y-auto md:overflow-hidden bg-surface-container-lowest'
              : 'flex-1 p-margin-mobile md:p-margin-desktop 2xl:p-10 flex flex-col gap-6 2xl:gap-8 max-w-7xl 2xl:max-w-[1800px] mx-auto w-full'
          }
        >
          {children}
        </main>
      </div>
    </div>
  );
}

export default AdminLayout;
